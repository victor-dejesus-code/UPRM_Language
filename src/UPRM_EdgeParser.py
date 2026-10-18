from ply.yacc import yacc

from UPRM_EdgeLexer import UPRM_EdgeLexer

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

class AST_ARRAY_LITERAL(ASTNode):
    def __init__(self, elements):
        self.elements = elements  

    def __repr__(self):
        return f"Array literal(elements - {self.elements})"

class AST_ARRAY_ACCESS(ASTNode):
    def __init__(self, array, index):
        self.array = array    
        self.index = index    

    def __repr__(self):
        return f"Array access(array - {self.array}, index - {self.index})"

# The Parser makes the rule blocks for theUPRM language.
class UPRM_EdgeParser():
    tokens = UPRM_EdgeLexer.tokens

    start = 'statement'

    precedence = (
         ('nonassoc', '<', '>', '<=', '>=', '==', '=', '!='),  # Nonassociative operators
        ('left', '+', '-'),
        ('left', '*', '/'),
        ('right', 'UMINUS') #Unary minus operator set to high priority.
    )
    def __init__(self):
        self.lexer = UPRM_EdgeLexer()
        self.parser = yacc(module=self)

    def parse(self, data):
        return self.parser.parse(data, lexer=self.lexer.lexer)

    #Statements and simple methods
    
    def p_Statments(self, p):
         '''statement : statement statement  
                      | statement  '''
         if len(p) == 3:
              p[0] = AST_STATEMENTS(p[1], p[2])
         else:
              p[0] = p[1]

    def p_statement_assign(self, p): # assigns semi colons to assignments
        '''statement : assignment ';' '''
        p[0] = p[1] 

    def p_Return(self, p):
        '''statement : RETURN expression ';' '''
        p[0] = AST_RETURN(p[2])

    def p_Print(self, p):
        '''statement : PRINT '(' expression ')' ';' '''
        p[0] = AST_PRINT(p[3])

    # If statements, loops and functions.
    
    def p_IF_statement(self, p):
        '''statement : IF '(' expression ')' '{' statement '}' '''
        p[0] = AST_IF_NODE(p[3], p[6])

    def p_IF_ELSE_statement(self, p):
        '''statement : IF '(' expression ')' '{' statement '}' ELSE '{' statement '}' '''
        p[0] =  AST_IF_NODE(p[3], p[6], p[10])

    def p_While(self, p):
        '''statement : WHILE '(' expression ')' '{' statement '}' '''
        p[0] = AST_WHILE(p[3], p[6])

    def p_For(self, p):
        '''statement : FOR '(' assignment ';' expression ';' assignment ')' '{' statement '}' '''
        p[0] = AST_FOR(p[3], p[5], p[7], p[10])

    def p_Function(self, p):
        '''statement : FUNC IDENTIFIER '(' IDENTIFIER ')' '{' statement '}' '''
        p[0] = AST_FUNCTION(p[2], p[4], p[7])

    def p_Function_Call(self, p):
        '''expression : IDENTIFIER '(' expression ')' '''
        p[0] = AST_CALL(p[1], p[3])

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
        '''
        p[0] = AST_LITERALS(p[1])

    def p_expression_array_literal(self, p):
        '''expression : '[' expression_list ']' 
                      | '[' ']' '''
        if len(p) == 4:
            p[0] = AST_ARRAY_LITERAL(p[2])
        else:
            p[0] = AST_ARRAY_LITERAL([])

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




