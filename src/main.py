import sys
import UPRM_EdgeLexer
# if argv length is not 2 we cannot read the file 
if len(sys.argv) != 2:
    print("missing argument")
    sys.exit(1)
# here we use open function to read the file from the CL
with open(sys.argv[1],'r') as file:
    content = file.read()

LexerTest = UPRM_EdgeLexer.UPRM_EdgeLexer()
LexerTest.create()
print(content + '\n')
LexerTest.test(content)