import sys
from UPRM_EdgeLexer import UPRM_EdgeLexer
from UPRM_EdgeParser import UPRM_EdgeParser
import ply.lex as lex
import ply.yacc as yacc


if len(sys.argv) != 2:
    print("missing argument")
    sys.exit(1)

with open(sys.argv[1], 'r') as file:
    content = file.read() 

lexer = UPRM_EdgeLexer()
lexer.create()
parser = UPRM_EdgeParser(lexer=lexer)

try:
    parser.parse(content)
    print("Parsed successfully")

except (lex.LexError, SyntaxError) as error:
    print(error.args[0])
