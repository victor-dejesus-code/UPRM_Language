import ply.yacc as yacc
from UPRM_EdgeASTNodes import *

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