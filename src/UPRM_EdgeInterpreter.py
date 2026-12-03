from UPRM_EdgeASTNodes import *
from UPRM_EdgeEnvironment import UPRM_EdgeEnvironment
from UPRM_EdgeMemoryAwareObject import UPRM_EdgeMemoryAwareObject
from UPRM_EdgeMemoryAwareObject import *

class HasReturned:
    def __init__(self, value):
        self.value = value
        self.has_returned = True
class UPRM_EdgeInterpreter:

    def __init__(self, ast):
        self.ast = ast
        self.environment = UPRM_EdgeEnvironment()
        self.memory = UPRM_EdgeMemoryAwareObject()

    def run(self):
        return self.visit(self.ast, self.environment)

    # Dynamic Dispatch
    def visit(self, node, environment):
        method_name = f'visit_{type(node).__name__}'
        method = getattr(self, method_name, self.no_visit_method)
        return method(node, environment)

    def no_visit_method(self, node, environment):
        raise Exception(f'No visit_{type(node).__name__} method defined')

    # Statements
    def visit_AST_STATEMENTS(self, node, environment):
        statement1 = self.visit(node.statement1, environment)
        if isinstance(statement1, HasReturned):
            return statement1

        return self.visit(node.statement2, environment)

    # Literals
    def visit_AST_LITERALS(self, node, environment):
        return node.value

    # Variables
    def visit_AST_VARIABLE(self, node, environment):
        return environment.lookup(node.name)

    # Variable declaration
    def visit_AST_LET(self, node, environment):
        value = self.visit(node.expr, environment)
        environment.define(node.name, value)

    # Variable assignment
    def visit_AST_ASSIGN(self, node, environment):
        value = self.visit(node.expr, environment)
        environment.assign(node.name, value)

    # Print
    def visit_AST_PRINT(self, node, environment):
        value = self.visit(node.value, environment)

        if type(value) is bool:
            print(str(value).lower())
        else:
            print(value)

    # Binary operations
    def visit_AST_Op(self, node, environment):
        left = self.visit(node.left, environment)
        right = self.visit(node.right, environment)

        # Arithmetic type checking
        if node.op in ('+', '-', '*', '/', '%'):
            if type(left) not in (int, float) or type(right) not in (int, float):
                raise TypeError("Invalid operand types")

        # Arithmetic operations
        if node.op == '+':
            return left + right

        elif node.op == '-':
            return left - right

        elif node.op == '*':
            return left * right

        elif node.op == '/':
            if right == 0:
                raise ZeroDivisionError("division by zero")

            if type(left) is int and type(right) is int:
                return left // right

            return left / right

        elif node.op == '%':
            return left % right

        # Comparison operations
        elif node.op == '==':
            return left == right

        elif node.op == '!=':
            return left != right

        elif node.op == '<':
            return left < right

        elif node.op == '>':
            return left > right

        elif node.op == '<=':
            return left <= right

        elif node.op == '>=':
            return left >= right

        else:
            raise ValueError(f"Unknown operator: {node.op}")
    # Unary operations
    def visit_AST_UNARY(self, node, environment):
        value = self.visit(node.num, environment)

        if type(value) not in (int, float):
            raise TypeError("Invalid operand type")

        if node.uminus == '-':
            return -value

        raise ValueError(f"Unknown unary operator: {node.uminus}")

    # If statements
    def visit_AST_IF_NODE(self, node, environment):
        if self.visit(node.condition, environment):
            return self.visit(node.statement, environment)
        elif node.else_state is not None:
            return self.visit(node.else_state, environment)

    # While loop
    def visit_AST_WHILE(self, node, environment):
        while self.visit(node.condition, environment):
            result = self.visit(node.statement, environment)

            if isinstance(result, HasReturned):
                return result

    # For loop
    def visit_AST_FOR(self, node, environment):
        self.visit(node.initiate, environment)

        while self.visit(node.condition, environment):
            result = self.visit(node.statement, environment)

            if isinstance(result, HasReturned):
                return result

            self.visit(node.update, environment)

    # Function definition
    def visit_AST_FUNCTION(self, node, environment):
        environment.define(node.name, node)

    # Function call
    def visit_AST_CALL(self, node, environment):
        try:
            function = environment.lookup(node.name)
        except NameError as error:
            raise UndefinedFunctionError(f"Undefined function {node.name}") from error

        if not isinstance(function, AST_FUNCTION):
            raise UndefinedFunctionError(f"{node.name} is not a function")

        if len(node.args) != len(function.params):
            raise WrongArgumentCountError(
                f"Function {node.name} expects {len(function.params)} arguments, "
                f"but got {len(node.args)}"
            )

        local_env = UPRM_EdgeEnvironment(parent=environment)

        for param, arg in zip(function.params, node.args):
            local_env.define(param, self.visit(arg, environment))

        # Save previous memory context
        previous_memory = self.memory

        try:
            # Activate memory budget for this function call
            if 'memory' in function.memory:
                self.memory = UPRM_EdgeMemoryAwareObject()
                self.memory.setBudget(function.memory['memory'])
                self.memory.function_name = function.name

            result = self.visit(function.statement, local_env)

            if isinstance(result, HasReturned):
                return result.value

            return None

        finally:
            # Restore previous memory context
            self.memory = previous_memory

    # Return
    def visit_AST_RETURN(self, node, environment):
        value = self.visit(node.value, environment)
        return HasReturned(value)

    # Array constructor
    def visit_AST_ARRAY_CONSTRUCTOR(self, node, environment):
        size = self.visit(node.size, environment)

        if type(size) is not int or size < 0:
            raise ValueError("Invalid array size")

        if not self.memory.isOnBudget(size):
            raise MemoryBudgetError(
                f"Memory budget exceeded in function '{self.memory.function_name}'"
            )

        return [None] * size

    # Array access
    def visit_AST_ARRAY_ACCESS(self, node, environment):
        array = self.visit(node.array, environment)
        index = self.visit(node.index, environment)
        return array[index]

    # Array assignment
    def visit_AST_ARRAY_ASSIGN(self, node, environment):
        array = environment.lookup(node.name)
        index = self.visit(node.index, environment)
        value = self.visit(node.value, environment)
        array[index] = value

    # Annotation
    def visit_AST_ANNOTATION(self, node, environment):
        return node.name, self.visit(node.value, environment)

    # Function with annotation
    def visit_AST_FUNCTION_WITH_ANNOTATION(self, node, environment):
        name, budget = self.visit(node.annotation, environment)

        function = AST_FUNCTION(
            node.name,
            node.params,
            node.statement
        )

        function.memory[name] = budget
        environment.define(function.name, function)
