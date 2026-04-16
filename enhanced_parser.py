# enhanced_parser.py
from lexer import TokenType
from ast_nodes import *

class EnhancedParser:
    def __init__(self, lexer):
        self.lexer = lexer
        self.current_token = lexer.get_next_token()
        self.current_line = 1

    def error(self, msg="Syntax error"):
        raise Exception(f"Syntax error at line {self.current_line}: {msg}")

    def eat(self, token_type):
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            self.error(f"Expected {token_type}, got {self.current_token.type}")

    def parse_program(self):
        statements = []
        while self.current_token.type != TokenType.TOK_EOF:
            statements.append(self.parse_statement())
        return ProgramNode(statements)

    def parse_statement(self):
        token = self.current_token.type

        if token == TokenType.TOK_IDENT:
            return self.parse_assignment()
        elif token == TokenType.TOK_PRINT:
            return self.parse_print()
        elif token == TokenType.TOK_IF:
            return self.parse_if()
        elif token == TokenType.TOK_WHILE:
            return self.parse_while()
        else:
            self.error("Unknown statement")

    def parse_assignment(self):
        name = self.current_token.value
        self.eat(TokenType.TOK_IDENT)
        self.eat(TokenType.TOK_ASSIGN)
        expr = self.parse_expression()
        node = AssignmentNode(IdentifierNode(name), expr)
        # Add line number if we add line attribute to nodes
        return node

    def parse_print(self):
        self.eat(TokenType.TOK_PRINT)
        self.eat(TokenType.TOK_LPAREN)
        expr = self.parse_expression()
        self.eat(TokenType.TOK_RPAREN)
        return PrintNode(expr)

    def parse_if(self):
        self.eat(TokenType.TOK_IF)
        condition = self.parse_condition()
        self.eat(TokenType.TOK_COLON)
        then_branch = self.parse_statement()
        else_branch = None
        if self.current_token.type == TokenType.TOK_ELSE:
            self.eat(TokenType.TOK_ELSE)
            self.eat(TokenType.TOK_COLON)
            else_branch = self.parse_statement()
        return IfNode(condition, then_branch, else_branch)

    def parse_while(self):
        self.eat(TokenType.TOK_WHILE)
        condition = self.parse_condition()
        self.eat(TokenType.TOK_COLON)
        body = self.parse_statement()
        return WhileNode(condition, body)

    def parse_condition(self):
        left = self.parse_expression()
        operator = self.current_token.type
        if operator not in (
            TokenType.TOK_GT,
            TokenType.TOK_LT,
            TokenType.TOK_GTE,
            TokenType.TOK_LTE,
            TokenType.TOK_EQ,
            TokenType.TOK_NEQ
        ):
            self.error("Expected comparison operator")
        self.eat(operator)
        right = self.parse_expression()
        return ConditionNode(left, operator, right)

    def parse_expression(self):
        node = self.parse_term()
        while self.current_token.type in (TokenType.TOK_PLUS, TokenType.TOK_MINUS):
            op = self.current_token.type
            self.eat(op)
            node = BinaryOpNode(node, op, self.parse_term())
        return node

    def parse_term(self):
        node = self.parse_factor()
        while self.current_token.type in (TokenType.TOK_MUL, TokenType.TOK_DIV):
            op = self.current_token.type
            self.eat(op)
            node = BinaryOpNode(node, op, self.parse_factor())
        return node

    def parse_factor(self):
        token = self.current_token
        if token.type == TokenType.TOK_NUMBER:
            self.eat(TokenType.TOK_NUMBER)
            return NumberNode(token.value)
        elif token.type == TokenType.TOK_IDENT:
            self.eat(TokenType.TOK_IDENT)
            return IdentifierNode(token.value)
        elif token.type == TokenType.TOK_LPAREN:
            self.eat(TokenType.TOK_LPAREN)
            node = self.parse_expression()
            self.eat(TokenType.TOK_RPAREN)
            return node
        else:
            self.error("Invalid factor")