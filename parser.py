from typing import List, Tuple, Union
from tables import RULES, ACTION_TABLE, GOTO_TABLE

# parsetree wrapper for visual rep of parse tree node, mostly to follow structure
class ParseTree:
    # init as root
    def __init__(self, root):
        self.root = root

    # construct from root node
    def __repr__(self):
        return self.root.construct()

class Node:
    def __init__(self, symbol, children=None):
        self.symbol = symbol
        self.children = children or []

    def construct(self, prefix='', is_last=False):
        lines = []
        # choose link based on position 
        if prefix == '':
            lines.append(self.symbol)
        else:
            lines.append(prefix + ('[__ ' if is_last else '|-- ') + self.symbol)

        # if there are children create prefix and handle them
        if self.children:
            # indent/mark further based on if there are more children
            if prefix == '':
                new_prefix = '    '
            else:
                new_prefix = prefix + ('    ' if is_last else '|   ')

            num_children = len(self.children) - 1
            
            # iterate over children while retaining index to check if it is the last child
            for i, child in enumerate(self.children):
                # set true if index equals last child
                last_child = (i == num_children)
                # run construction for children then append
                child_lines = child.construct(new_prefix, last_child)
                lines.append(child_lines)
        # finally join the lines with a new line separating them
        return "\n".join(lines)

class ErrorReport:
    def __init__(self, position: int, message: str):
        self.position = position
        self.message = message

def parser(tokens: List[str]) -> Tuple[bool, Union[ParseTree, ErrorReport]]:
    # init stack with starting state 0, tree_stack and index from 0
    stack = [0]
    tree_stack = []
    index = 0

    # add end-of-file token
    tokens.append('$')
    
    while True:
        # state is top of stack
        state = stack[-1]
        # token equal to token at index
        token = tokens[index]
        # start by selecting the action based on the state and token
        action = ACTION_TABLE.get((state, token))

        # if no action is found
        if action is None:
            return False, ErrorReport(index, f"unexpected token '{token}' in state {state}")

        # use cases for different actions
        match action[0]:
            # in case of shift append token + action to stack, and node to tree, move splitter
            case 'shift':
                stack.append(token)
                stack.append(action[1])
                tree_stack.append(Node(token))
                index += 1

            # in case of reduce
            case 'reduce':
                # set the production rule from table
                prod_rule = action[1]
                # get respective lhs and rhs from rule
                lhs, rhs = RULES[prod_rule]

                # check if rhs exists in rule, e.g. not epsilon prod
                if rhs:
                    # pop state + symbol
                    for i in range(len(rhs)):
                        stack.pop()
                        stack.pop()
                    # define children as last len(rhs) elements
                    children = tree_stack[-len(rhs):]
                    # remove from stack
                    tree_stack = tree_stack[:-len(rhs)]
                else:
                    # set no children if epsilon
                    children = []

                # add to tree, the new lhs w/ potential children
                tree_stack.append(Node(lhs, children))
                # get state after reduction
                state = stack[-1]
                # append the reduction to the stack
                stack.append(lhs)
                
                # set a goto and verify that a goto exists, if not throw error
                goto = GOTO_TABLE.get((state, lhs))
                if goto is None:
                    return False, ErrorReport(index, f"goto does not exist for state {state} and non-terminal {lhs}")
                
                stack.append(goto)
            # when parser accepts, return True and the ParseTree representation from the tree_stack
            case 'accept':
                return True, ParseTree(tree_stack[0])
            # if action is not known for some reason
            case _:
                return False, ErrorReport(index, f"unknown action {action}")