from UPRM_EdgeEnvironment import UPRM_EdgeEnvironment
class UPRM_EdgeInterpreter:

    def __init__(self, ast):
        self.ast = ast
        self.environment = UPRM_EdgeEnvironment()

    def run(self):
        return self.visit(self.ast, self.environment)

    # Dynamic Dispatch
    def visit(self, node, environment):
        method_name = f'visit_{type(node).__name__}'
        method = getattr(self, method_name, self.no_visit_method)
        return method(node, environment)

    def no_visit_method(self, node):
        raise Exception(f'No visit_{type(node).__name__} method defined')

    # Statements
    def visit_AST_STATEMENTS(self, node, environment):
        self.visit(node.statement1, environment)
        return self.visit(node.statement2, environment)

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
        print(value)

    # Unary operations
    def visit_AST_UNARY(self, node, environment):
        return -self.visit(node.num, environment)