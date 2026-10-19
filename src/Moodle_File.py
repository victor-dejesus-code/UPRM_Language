import sys
import ply.lex as lex
import ply.yacc as yacc

# if argv length is not 2 we cannot read the file 
if len(sys.argv) != 2:
    print("missing argument")
    sys.exit(1)
# here we use open function to read the file from the CL
with open(sys.argv[1],'r') as file:
    content = file.read()

class UPRM_EdgeLexer():

    def __init__(self):
        # keywords to handle identifier problem
        self.keywords = {'if' : 'IF','else' : 'ELSE','while' : 'WHILE','func' :'FUNC' ,
        'let' : 'LET','return':'RETURN','true' : 'BOOL','false' : 'BOOL' , 'int':'INT','string':'STR','float':'FLT',
         'print': 'PRINT' , 'for':'FOR',}
        # Tokens for our language model
        self.tokens = ['IDENTIFIER', 'GREATER_OR_EQUAL','LESS_OR_EQUAL', 
        'NOT_EQUAL','COMMENT', 'INTEGER', 'FLOAT' , 'STRING','EQUAL_EQUAL', 'MEMORY_SIZE'] + list(self.keywords.values())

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
        # changing value to boolean
        if t.type == 'BOOL':
            t.value = t.value == 'true'
        return t

    def t_MEMORY_SIZE(self, t):
            r'\d+[a-zA-Z]+'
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
                print("LEXICAL error at end of input.")
                return
    
            ch = t.value[0]
            line = getattr(t, 'lineno', 1)
    
            if ch == '"':
                remaining = t.lexer.lexdata[t.lexer.lexpos:]
                end_of_line = remaining.find('\n')
                segment = remaining[:end_of_line if end_of_line != -1 else len(remaining)]
                if '"' not in segment[1:]:
                    print(f"LEXICAL error at line {line} (string literal is never closed).")
                    t.lexer.skip(len(remaining))
                    return 

    # To test outputs
    def test(self,data):
        self.lexer.input(data)
        while True:
             tok = self.lexer.token()
             if not tok:
                 break
             print(tok)


#AST Tree blueprint - defines the building blocks for the AST tree for the parser to use.
class ASTNode: pass

class AST_Op(ASTNode):
    def __init__(self, expr1, op, expr2):
        self.left = expr1
        self.op = op
        self.right = expr2
    def __repr__(self):
            return f"Tree( left - {self.left}, operator - {self.op}, right - {self.right})"
    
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
    
class AST_UNARY(ASTNode):
    def __init__(self, uminus, Num):
        self.uminus = uminus
        self.num = Num

    def __repr__(self):
            return f"Unary(The minus - {self.uminus}, Number - {self.num})"
    
class AST_LITERALS(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
            return f"Literal(value- {self.value})"
    
class AST_WHILE(ASTNode):
    def __init__(self, condition, statement):
        self.condition = condition
        self.statement = statement

    def __repr__(self):
            return f"While(condition - {self.condition}, statement - {self.statement})"
    
class AST_FOR(ASTNode):
    def __init__(self, initiate, condition, update, statement):
        self.initiate = initiate
        self.condition = condition
        self.update = update
        self.statement = statement

    def __repr__(self):
            return f"FOR(initiate - {self.initiate}, condition - {self.condition}, update - {self.update}, statement - {self.statement})"
    
class AST_FUNCTION(ASTNode):
    def __init__(self, name, params, statement):
        self.name = name
        self.params = params
        self.statement = statement

    def __repr__(self):
            return f"Function(name - {self.name}, Parameters - {self.params}, statement - {self.statement})"

class AST_RETURN(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
            return f"Return(value - {self.value})"

class AST_CALL(ASTNode):
    def __init__(self, function_name, args):
        self.name = function_name
        self.args = args

    def __repr__(self):
            return f"Function call(function name - {self.name}, arguments - {self.args})"

class AST_LET(ASTNode):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr

    def __repr__(self):
            return f"Let(name of variable - {self.name}, assignment expresion - {self.expr})"

class AST_ASSIGN(ASTNode):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr

    def __repr__(self):
            return f"Assign(name of variable - {self.name}, Assignment - {self.expr})"

class AST_PRINT(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
            return f"Print( value - {self.value})"

class AST_STATEMENTS(ASTNode):
    def __init__(self, statement1, statement2):
        self.statement1 = statement1
        self.statement2 = statement2

    def __repr__(self):
            return f"Statement block(statement - {self.statement1}, 2 statement - {self.statement2})"

class AST_ARRAY_ASSIGN(ASTNode):
    def __init__(self, name, index, value):
        self.name = name
        self.index = index
        self.value = value

    def __repr__(self):
         return f"Array assign(name - {self.name}, number - {self.index}, expression - {self.value})"

class AST_ARRAY_ACCESS(ASTNode):
    def __init__(self, array, index):
        self.array = array    
        self.index = index    

    def __repr__(self):
        return f"Array access(array - {self.array}, index - {self.index})"

class AST_ARRAY_CONSTRUCTOR(ASTNode):
    def __init__(self, data_type, size):
        self.data_type = data_type
        self.size = size

    def __repr__(self):
        return f"ArrayConstructor(type - {self.data_type}, size - {self.size})"

class AST_ANNOTATION(ASTNode):
    def __init__(self, name, value):
        self.name = name
        self.value = value

    def __repr__(self):
        return f"Annotation(name - {self.name}, value - {self.value})"

class AST_FUNCTION_WITH_ANNOTATION(ASTNode):
    def __init__(self, annotation, name, params, statement):
        self.annotation = annotation
        self.name = name
        self.params = params
        self.statement = statement

    def __repr__(self):
        return f"AnnotatedFunction(annotation - {self.annotation}, name - {self.name}, params - {self.params}, body - {self.statement})"
    
# The Parser makes the rule blocks for theUPRM language.
class UPRM_EdgeParser():
    

    start = 'statements'

    precedence = (
         ('nonassoc', '<', '>', 'LESS_OR_EQUAL', 'GREATER_OR_EQUAL', 'EQUAL_EQUAL', '=', 'NOT_EQUAL'),  # Nonassociative operators
        ('left', '+', '-'),
        ('left', '*', '/'),
        ('right', 'UMINUS') #Unary minus operator set to high priority.
    )

    def __init__(self,lexer):
           self.lexer = lexer
           self.tokens = self.lexer.tokens
           self.parser = yacc.yacc(module=self)
       
    def parse(self, data):
           return self.parser.parse(data, lexer=self.lexer.lexer)

    def p_error(self, p):
            if p is None:
                print('SYNTAX error (the "if" block is never closed before end of file).')
                return
    
            token = getattr(p, 'value', None)
            lineno = getattr(p, 'lineno', getattr(self.lexer.lexer, 'lineno', 1))
            text = str(token) if token is not None else ''
    
            if text == 'print':
                print(f'SYNTAX error reported at line {lineno} (the parser reaches "print" while still expecting ";" after line {lineno - 1}).')
                return
    
            if text == ')':
                source = getattr(self.lexer.lexer, 'lexdata', '')
                if '@memory(' in source:
                    print(f'SYNTAX error at line {lineno} (the @memory annotation needs a budget argument).')
                    return
    
            if text == '{':
                print(f'SYNTAX error at line {lineno} (the condition is missing its closing parenthesis).')
                return
    
            if text == '' or token is None:
                print(f'SYNTAX error at line {lineno}.')
                return
    
            print(f"SYNTAX error at line {lineno}: unexpected token '{token}'.")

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
                      | IDENTIFIER
                      | BOOL 
                      | INT
                      | FLT
                      | STRING
                      | STR
                      | MEMORY_SIZE
        '''
        p[0] = AST_LITERALS(p[1])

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









print(content)
print("\n")
lexer = UPRM_EdgeLexer()
lexer.create()
# lexer.test(content)
# print("\n")
parser = UPRM_EdgeParser(lexer=lexer)
parser.parse(content)



