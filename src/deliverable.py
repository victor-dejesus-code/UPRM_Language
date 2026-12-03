import sys
import ply.lex as lex
import ply.yacc as yacc


if len(sys.argv) != 2:
    print("missing argument")
    sys.exit(1)

with open(sys.argv[1], 'r') as file:
    content = file.read()

#######################################################################################################
#LEXER
class UPRM_EdgeLexer():

    def __init__(self):
        # keywords to handle identifier problem
        self.keywords = {'if' : 'IF','else' : 'ELSE','while' : 'WHILE','func' :'FUNC' ,
        'let' : 'LET','return':'RETURN','bool' : 'BOOL', 'int':'INT','string':'STR','float':'FLT',
         'print': 'PRINT' , 'for':'FOR', 'true':'TRUE' , 'false':'FALSE'}
        # Tokens for our language model
        self.tokens = ['IDENTIFIER', 'GREATER_OR_EQUAL','LESS_OR_EQUAL', 
        'NOT_EQUAL', 'INTEGER', 'FLOAT' , 'STRING','EQUAL_EQUAL', 'MEMORY_SIZE'] + list(self.keywords.values())
        
        # Based on documentation we can defined literals to reduced token definitions
        self.literals = ['+','-','*','/','%','(',')','{','}','>','<',';','=','!','.','@',',','[',']']
        
        # defining tokens
        self.t_ignore_COMMENT = r'//[^\n]*' # _ignore after to force token to be ignored
        self.t_NOT_EQUAL = r'!='
        self.t_GREATER_OR_EQUAL = r'>='
        self.t_LESS_OR_EQUAL = r'<='
        self.t_EQUAL_EQUAL = r'=='
        self.t_ignore = ' \t'  # this ignore spaces

    # with this we create lex object
    def create(self,**kwargs):
        self.lexer = lex.lex(module=self, **kwargs)

    # identifier definition that handles keywords
    def t_IDENTIFIER(self,t):
        r'[a-zA-Z_][a-zA-Z_0-9]*'
        t.type = self.keywords.get(t.value,'IDENTIFIER')    # checks keywords , if is not a keyword returns 'IDENTIFIER' as default
        if t.type == 'TRUE':
            t.value = True
        elif t.type == 'FALSE':
            t.value = False
        return t
    
    def t_MEMORY_SIZE(self, t):
        r'\d+\s*(b | kb | mb)'
        return t 
            
    # float definition that makes a python float
    def t_FLOAT(self, t):
        r'\d+\.\d+'
        t.value = float(t.value)
        return t

    # integer definition that makes a python integer
    def t_INTEGER(self,t):
        r'\d+'
        t.value = int(t.value)
        return t
    # string definition
    def t_STRING(self , t):
        r'"[^"\n]*"'
        t.value = t.value[1:-1]
        return t    
    # left bracket literal 
    def t_LBRACKET(self,t):
        r'\{'
        t.type = '{'
        return t
    # left bracket literal 
    def t_RBRACKET(self,t):
        r'\}'
        t.type = '}'
        return t
    # track line numbers
    def t_newline(self,t):
        r'\n+'
        t.lexer.lineno += len(t.value)
    # verifies if there are invalid tokens and specifes the line
    def t_error(self, t):
        if t is None or t.value is None:
            raise lex.LexError('Error: unexpected token at end of input', '')

        ch = t.value[0]
        line = getattr(t, 'lineno', 1)

        if ch == '"':
            remaining = t.lexer.lexdata[t.lexer.lexpos:]
            end_of_line = remaining.find('\n')
            segment = remaining[:end_of_line if end_of_line != -1 else len(remaining)]
            if '"' not in segment[1:]:
                raise lex.LexError(f'Error: malformed string at line {line}', t.value)

        raise lex.LexError(f"Error: unexpected token ‘{ch}’ at line {line}", t.value)

    # To test outputs
    def test(self,data):
        self.lexer.input(data)
        while True:
             tok = self.lexer.token()
             if not tok:
                 break
             print(tok)


########################################################################################################
#AST NODES

#AST Tree blueprint - defines the building blocks for the AST tree for the parser to use.
class ASTNode: pass

class AST_Op(ASTNode):
    def __init__(self, expr1, op, expr2):
        self.left = expr1
        self.op = op
        self.right = expr2

    def __repr__(self):
            return f"Tree( left - {self.left}, operator - {self.op}, right - {self.right})"

    def evaluate(self,environment):
        if self.op == '+':
            return self.left.evaluate(environment) + self.right.evaluate(environment)
        elif self.op == '-':
            return self.left.evaluate(environment) - self.right.evaluate(environment)
        elif self.op == '*':
            return self.left.evaluate(environment) * self.right.evaluate(environment)
        elif self.op == '/':    
            return self.left.evaluate(environment) / self.right.evaluate(environment)
        elif self.op == '%':
            return self.left.evaluate(environment) % self.right.evaluate(environment)
        elif self.op == '==':
            return self.left.evaluate(environment) == self.right.evaluate(environment)
        elif self.op == '!=':
            return self.left.evaluate(environment) != self.right.evaluate(environment)
        elif self.op == '<':
            return self.left.evaluate(environment) < self.right.evaluate(environment)
        elif self.op == '>':
            return self.left.evaluate(environment) > self.right.evaluate(environment)
        elif self.op == '<=':
            return self.left.evaluate(environment) <= self.right.evaluate(environment)
        elif self.op == '>=':
            return self.left.evaluate(environment) >= self.right.evaluate(environment)
        else:
            raise ValueError(f"Unknown operator: {self.op}")
    
class AST_IF_NODE(ASTNode):
    def __init__(self, condition, statement, else_state = None):
        self.condition = condition
        self.statement = statement
        self.else_state = else_state

    def __repr__(self):
        if self.else_state != None:
             return f"IF(condition -{self.condition}, statement block - {self.statement}, else_statement -{self.else_state})" 
        else:
            return f"IF(condition -{self.condition}, statement block - {self.statement})"

    def evaluate(self, environment):
        if self.condition.evaluate(environment):
            return self.statement.evaluate(environment)
        elif self.else_state is not None:
            return self.else_state.evaluate(environment)
        else:
            return None
    
class AST_UNARY(ASTNode):
    def __init__(self, uminus, Num):
        self.uminus = uminus
        self.num = Num

    def __repr__(self):
            return f"Unary(The minus - {self.uminus}, Number - {self.num})"

    def evaluate(self, environment):
        if self.uminus == '-':
            return -self.num.evaluate(environment)
        else:
            raise ValueError(f"Unknown unary operator: {self.uminus}")
    
class AST_LITERALS(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
            return f"Literal(value- {self.value})"

    def evaluate(self, environment):
        return self.value

class AST_VARIABLE(ASTNode):
    def __init__(self, name):
        self.name = name

    def __repr__(self):
            return f"Variable(name - {self.name})"

    def evaluate(self, environment):
        return environment.lookup(self.name)
    
class AST_WHILE(ASTNode):
    def __init__(self, condition, statement):
        self.condition = condition
        self.statement = statement

    def __repr__(self):
            return f"While(condition - {self.condition}, statement - {self.statement})"

    def evaluate(self, environment):
        while self.condition.evaluate(environment):
            self.statement.evaluate(environment)
    
class AST_FOR(ASTNode):
    def __init__(self, initiate, condition, update, statement):
        self.initiate = initiate
        self.condition = condition
        self.update = update
        self.statement = statement

    def __repr__(self):
            return f"FOR(initiate - {self.initiate}, condition - {self.condition}, update - {self.update}, statement - {self.statement})"

    def evaluate(self, environment):
        self.initiate.evaluate(environment)
        while self.condition.evaluate(environment):
            self.statement.evaluate(environment)
            self.update.evaluate(environment)
class AST_FUNCTION(ASTNode):
    def __init__(self, name, params, statement):
        self.name = name
        self.params = params
        self.statement = statement
        self.memory = {}

    def __repr__(self):
            return f"Function(name - {self.name}, Parameters - {self.params}, statement - {self.statement})"

    def evaluate(self, environment):

        environment.define(self.name, self)
    
class AST_RETURN(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
            return f"Return(value - {self.value})"

    def evaluate(self, environment):
        return self.value.evaluate(environment)

class AST_CALL(ASTNode):
    def __init__(self, function_name, args):
        self.name = function_name
        self.args = args

    def __repr__(self):
            return f"Function call(function name - {self.name}, arguments - {self.args})"

    def evaluate(self, environment):
        function = environment.lookup(self.name)
        if not isinstance(function, AST_FUNCTION):
            raise ValueError(f"{self.name} is not a function")
        
        if len(self.args) != len(function.params):
            raise ValueError(f"Function {self.name} expects {len(function.params)} arguments, but got {len(self.args)}")
        
        local_env = UPRM_EdgeEnvironment(parent=environment)
        for param, arg in zip(function.params, self.args):
            local_env.define(param, arg.evaluate(environment))
        
        return function.statement.evaluate(local_env)
        

class AST_LET(ASTNode):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr

    def __repr__(self):
            return f"Let(name of variable - {self.name}, assignment expresion - {self.expr})"

    def evaluate(self, environment):
        environment.define(self.name, self.expr.evaluate(environment))

class AST_ASSIGN(ASTNode):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr

    def __repr__(self):
            return f"Assign(name of variable - {self.name}, Assignment - {self.expr})"

    def evaluate(self, environment):
        environment.assign(self.name, self.expr.evaluate(environment))

class AST_PRINT(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
            return f"Print( value - {self.value})"

    def evaluate(self, environment):
        print(self.value.evaluate(environment))

class AST_STATEMENTS(ASTNode):
    def __init__(self, statement1, statement2):
        self.statement1 = statement1
        self.statement2 = statement2

    def __repr__(self):
            return f"Statement block(statement - {self.statement1}, 2 statement - {self.statement2})"

    def evaluate(self,environment):
        self.statement1.evaluate(environment)
        self.statement2.evaluate(environment)

class AST_ARRAY_ASSIGN(ASTNode):
    def __init__(self, name, index, value):
        self.name = name
        self.index = index
        self.value = value

    def __repr__(self):
         return f"Array assign(name - {self.name}, number - {self.index}, expression - {self.value})"

    def evaluate(self, environment):
        array = environment.lookup(self.name)
        array[self.index.evaluate(environment)] = self.value.evaluate(environment)

class AST_ARRAY_ACCESS(ASTNode):
    def __init__(self, array, index):
        self.array = array    
        self.index = index    

    def __repr__(self):
        return f"Array access(array - {self.array}, index - {self.index})"

    def evaluate(self, environment):
        return self.array.evaluate(environment)[self.index.evaluate(environment)]

class AST_ARRAY_CONSTRUCTOR(ASTNode):
    def __init__(self, data_type, size):
        self.data_type = data_type
        self.size = size

    def __repr__(self):
        return f"ArrayConstructor(type - {self.data_type}, size - {self.size})"

    def evaluate(self, environment):
        return [None] * self.size.evaluate(environment)

class AST_ANNOTATION(ASTNode):
    def __init__(self, name, value):
        self.name = name
        self.value = value

    def __repr__(self):
        return f"Annotation(name - {self.name}, value - {self.value})"

    def evaluate(self, environment):
        return (self.name, self.value.evaluate(environment))

class AST_FUNCTION_WITH_ANNOTATION(ASTNode):
    def __init__(self, annotation, name, params, statement):
        self.annotation = annotation
        self.name = name
        self.params = params
        self.statement = statement

    def __repr__(self):
        return f"AnnotatedFunction(annotation - {self.annotation}, name - {self.name}, params - {self.params}, body - {self.statement})"

    def evaluate(self,environment):
        # Evaluate the annotation and define the function in the environment
        name, value = self.annotation.evaluate(environment)
        function = AST_FUNCTION(self.name, self.params, self.statement)
        function.memory[name] = value
        function.evaluate(environment)
        
#####################################################################################################################        
#PARSER

# The Parser makes the rule blocks for theUPRM language.
class UPRM_EdgeParser():
    

    start = 'statements'

    precedence = (
        ('nonassoc', '<', '>', 'LESS_OR_EQUAL', 'GREATER_OR_EQUAL', 'EQUAL_EQUAL', '=', 'NOT_EQUAL'),  # Nonassociative operators
        ('left', '+', '-'),
        ('left', '*', '/' , '%'),
        ('right', 'UMINUS') #Unary minus operator set to high priority.
    )

    def __init__(self,lexer):
        self.lexer = lexer
        self.tokens = self.lexer.tokens
        self.parser = yacc.yacc(module=self, debug=False)
       
    def parse(self, data):
           return self.parser.parse(data, lexer=self.lexer.lexer)

    def p_error(self, p):
        if p is None:
            raise SyntaxError("Error: missing closing '}'")

        token = getattr(p, 'value', None)
        lineno = getattr(p, 'lineno', getattr(self.lexer.lexer, 'lineno', 1))
        text = str(token) if token is not None else ''
        source = getattr(self.lexer.lexer, 'lexdata', '')

        if text == 'print':
            print_line = max(1, lineno - 1)
            raise SyntaxError(f"Error: expected ‘;’ at line {print_line}")

        if text == ')' and '@memory(' in source:
            raise SyntaxError(f'Error: malformed @memory annotation at line {lineno}')

        if text == '{':
            raise SyntaxError(f"Error: missing closing ')' at line {lineno}")

        raise SyntaxError(f"Error: unexpected token ‘{text}’ at line {lineno}")


    #Statements and simple methods
    
    def p_Statements(self, p):
         '''statements : statements statement  
                      | statement  '''
         if len(p) == 3:
              p[0] = AST_STATEMENTS(p[1], p[2])
         else:
              p[0] = p[1]

    def p_statement_assign(self, p): # assigns semi colons to assignments
        '''statement : assignment ';' '''
        p[0] = p[1] 

    def p_statement_expression(self, p):
        '''statement : expression ';' '''
        p[0] = p[1]

    def p_Return(self, p):
        '''statement : RETURN expression ';' '''
        p[0] = AST_RETURN(p[2])

    def p_Print(self, p):
        '''statement : PRINT '(' expression ')' ';' '''
        p[0] = AST_PRINT(p[3])

    # If statements, loops and functions.
    
    def p_IF_statement(self, p):
        '''statement : IF '(' expression ')' '{' statements '}' '''
        p[0] = AST_IF_NODE(p[3], p[6])

    def p_IF_ELSE_statement(self, p):
        '''statement : IF '(' expression ')' '{' statements '}' ELSE '{' statements '}' '''
        p[0] =  AST_IF_NODE(p[3], p[6], p[10])

    def p_While(self, p):
        '''statement : WHILE '(' expression ')' '{' statements '}' '''
        p[0] = AST_WHILE(p[3], p[6])

    def p_For(self, p):
        '''statement : FOR '(' assignment ';' expression ';' assignment ')' '{' statements '}' '''
        p[0] = AST_FOR(p[3], p[5], p[7], p[10])

    def p_Function(self, p):
        '''statement : FUNC IDENTIFIER '(' opt_params ')' '{' statements '}' '''
        p[0] = AST_FUNCTION(p[2], p[4], p[7])

    def p_opt_params(self, p):
        '''opt_params : param_list
                  | '''
        p[0] = p[1] if len(p) > 1 else []

    def p_param_list(self, p):
        '''param_list : param_list ',' IDENTIFIER
                  | IDENTIFIER '''
        if len(p) == 4:
            p[0] = p[1] + [p[3]]
        else:
            p[0] = [p[1]]

    def p_annotation(self, p):
        '''annotation : '@' IDENTIFIER '(' expression ')' '''
        p[0] = AST_ANNOTATION(p[2], p[4])

    def p_statement_annotated(self, p):
        '''statement : annotation statement '''
    
        p[0] = AST_FUNCTION_WITH_ANNOTATION(
            p[1], p[2].name, p[2].params, p[2].statement
        )

    def p_Function_Call(self, p):
        '''expression : IDENTIFIER '(' expression_list ')' 
                      | IDENTIFIER '(' ')' 
        '''
        if len(p) == 5:
            
            if p[1] == 'array':
                p[0] = AST_ARRAY_CONSTRUCTOR(p[3][0], p[3][1]) # p[3] is [type, size] from expression_list
            else:
                p[0] = AST_CALL(p[1], p[3])
        else:
            p[0] = AST_CALL(p[1], [])

    # Assignments and literals with operations and lists.

    def p_Assign(self, p):
        '''assignment : LET IDENTIFIER '=' expression 
                      | IDENTIFIER '=' expression 
                      | IDENTIFIER '[' expression ']' '=' expression 
        '''
        if len(p) == 5:
            p[0] = AST_LET(p[2], p[4])
        elif len(p) == 4:
            p[0] = AST_ASSIGN(p[1], p[3])
        else:
            p[0] = AST_ARRAY_ASSIGN(p[1], p[3], p[6])
    
    def p_Math_expressions(self, p):
        '''expression : expression '+' expression
                      | expression '-' expression
                      | expression '*' expression
                      | expression '/' expression
                      | expression '%' expression
        '''
        p[0] = AST_Op(p[1], p[2], p[3])

    def p_Uminus(self, p):
        '''expression : '-' expression %prec UMINUS '''
        p[0] = AST_UNARY(p[1], p[2])
            
    def p_Parenthesis(self, p):
        '''expression : '(' expression ')' '''
        p[0] = p[2]

    def p_Comparisons(self, p):
        '''expression : expression '<' expression
                      | expression '>' expression
                      | expression EQUAL_EQUAL expression
                      | expression LESS_OR_EQUAL expression
                      | expression GREATER_OR_EQUAL expression
                      | expression NOT_EQUAL expression 
        '''
        p[0] = AST_Op(p[1], p[2], p[3])     

    def p_Literals(self, p):
        '''expression : INTEGER
                      | FLOAT
                      | BOOL 
                      | INT
                      | FLT
                      | STRING
                      | STR
                      | MEMORY_SIZE
                      | TRUE
                      | FALSE
        '''
        p[0] = AST_LITERALS(p[1])

    def p_variable(self, p):
        '''expression : IDENTIFIER'''
        p[0] = AST_VARIABLE(p[1])

    def p_expression_list(self, p):
        '''expression_list : expression_list ',' expression
                           | expression '''
        if len(p) == 4:
            p[0] = p[1] + [p[3]]
        else:
            p[0] = [p[1]]

    def p_expression_array_access(self, p):
        '''expression : expression '[' expression ']' '''
        p[0] = AST_ARRAY_ACCESS(p[1], p[3])  
#######################################################################################################################
#INTERPRETER
class HasReturned:
    def __init__(self, value):
        self.value = value
        self.has_returned = True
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

    def no_visit_method(self, node, environment):
        raise Exception(f'No visit_{type(node).__name__} method defined')

    # Statements
    def visit_AST_STATEMENTS(self, node, environment):
        statement1 = self.visit(node.statement1, environment)
        if statement1 is not None and isinstance(statement1, HasReturned):
            if statement1.has_returned:
                return statement1
        statement2 = self.visit(node.statement2, environment)
        return statement2
        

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

        if result is not None and isinstance(result, HasReturned):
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
        function = environment.lookup(node.name)

        if not isinstance(function, AST_FUNCTION):
            raise ValueError(f"{node.name} is not a function")

        if len(node.args) != len(function.params):
            raise ValueError(
                f"Function {node.name} expects {len(function.params)} arguments, "
                f"but got {len(node.args)}"
            )

        local_env = UPRM_EdgeEnvironment(parent=environment)

        for param, arg in zip(function.params, node.args):
            local_env.define(param, self.visit(arg, environment))
    
        result = self.visit(function.statement, local_env)
        if isinstance(result, HasReturned):
            return result.value
        return None

    # Return
    def visit_AST_RETURN(self, node, environment):
        has_returned = HasReturned(self.visit(node.value, environment))
        return has_returned

    # Array constructor
    def visit_AST_ARRAY_CONSTRUCTOR(self, node, environment):
        size = self.visit(node.size, environment)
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
        return (node.name, self.visit(node.value, environment))

    # Function with annotation
    def visit_AST_FUNCTION_WITH_ANNOTATION(self, node, environment):
        name, value = self.visit(node.annotation, environment)

        function = AST_FUNCTION(
            node.name,
            node.params,
            node.statement
        )

        function.memory[name] = value
        environment.define(function.name, function)

#######################################################################################################################################
# Lexical Environment

class UPRM_EdgeEnvironment:
    def __init__(self,parent = None):
        self.bindings = {}
        self.parent = parent

    # defining a variable
    def define(self,name,value):
        self.bindings[name] = value

    # searching variable in environment
    def lookup(self, name):
        if name in self.bindings:
            return self.bindings[name]
        if self.parent:
            return self.parent.lookup(name)
        raise NameError (f"Undefined variable {name}")

    # assign operation
    def assign(self, name, value):
        if name in self.bindings:
            self.define(name,value)
        elif self.parent:
            self.parent.assign(name, value)
        else:
            raise NameError(f"Undefined variable {name}")


lexer = UPRM_EdgeLexer()
lexer.create()
parser = UPRM_EdgeParser(lexer=lexer)

try:
    
    ast = parser.parse(content)
    UPRM_EdgeInterpreter = UPRM_EdgeInterpreter(ast)
    UPRM_EdgeInterpreter.run()

except (lex.LexError, SyntaxError) as error:
    print(error.args[0])
    print ("Error: exiting with code 1")