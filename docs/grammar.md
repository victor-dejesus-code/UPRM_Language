# Grammar Definition 
## tokens
 - literals = { "{" , "}", "(",")",";", "," , "+","-","/","*","=" , "==" , "." , "!=" , ">" , "<" , "<=" , ">=" , "%" }
 - keywords = {func , if , while , for , if , else , return , true , false , let}
 - digits = {[0-9]}
 - identifier = {[a-zA-Z][a-zA-Z0-9]+}

 # BNF Grammar
```
<statements> ::= <statement>
               | <statements> <statement>

<statement> ::= <assignment> ";"
              | <expression> ";"
              | "return" <expression> ";"
              | "print" "(" <expression> ")" ";"
              | "if" "(" <expression> ")" <block>
              | "if" "(" <expression> ")" <block>
                "else" <block>
              | "while" "(" <expression> ")" <block>
              | "for" "(" <assignment> ";" <expression> ";"
                <assignment> ")" <block>
              | "func" <identifier> "(" <parameters> ")" <block>
              | <annotation> <statement>

<block> ::= "{" <statements> "}"

<assignment> ::= "let" <identifier> "=" <expression>
               | <identifier> "=" <expression>
               | <identifier> "(" <type>, <expression> ")"
                 "=" <expression>

<expression> ::= <literal>
               | <identifier>
               | "(" <expression> ")"
               | "-" <expression>
               | <expression> <operator> <expression>
               | <identifier> "(" <arguments> ")"
               | <expression> "[" <expression> "]"

<annotation> ::= "@" <identifier> "(" <expression> ")"

<parameters> ::= <identifier> { "," <identifier> }
               | ε

<arguments> ::= <expression> { "," <expression> }
              | ε

<operator> ::= "+"
             | "-"
             | "*"
             | "/"
             | "%"
             | "<"
             | ">"
             | "<="
             | ">="
             | "=="
             | "!="
<type> ::= "Int" 
         |"Float"
         |"String"
         |"Bool"
```