import ply.lex as lex

keywords = {
   'if' : 'IF',
   'else' : 'ELSE',
   'while' : 'WHILE',
   'func' :'FUNC' ,
   'let' : 'LET',
   'return':'RETURN',
   'true' : 'BOOL',
   'false' : 'BOOL'
}

tokens = ['LET', 'IDENTIFIER', 'GREATER_OR_EQUAL','LESS_OR_EQUAL', 
'NOT_EQUAL','COMMENT', 'INTEGER', 'FLOAT' , 'STRING'] + list(keywords.values())

literals = ['+','-','*','/','%','(',')','{','}','>','<',';','=','!']

# defining tokens
t_ignore_COMMENT = r'//[^\n]*' # _ignore after to force token to be ignored
t_NOT_EQUAL = r'\!\='
t_GREATER_OR_EQUAL = r'\>\='
t_LESS_OR_EQUAL = r'\<\='

def t_IDENTIFIER(t):
    r'[a-zA-Z_][a-zA-Z_0-9]*'
    t.type = keywords.get(t.value,'IDENTIFIER')    # checks keywords , if is not a keyword returns 'IDENTIFIER' as default

    # changing value to boolean
    if t.type == 'BOOL':
        t.value = t.value == 'true'
    return t

def t_INTEGER(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_FLOAT(t):
    r'\d+\.\d+'
    t.value = float(t.value)
    return t

def t_STRING(t):
    r'"[^"\n]*"'
    return t        