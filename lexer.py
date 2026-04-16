# lexer.py
import re
from enum import Enum, auto


class TokenType(Enum):
    # Keywords
    TOK_IF = auto()
    TOK_ELSE = auto()
    TOK_WHILE = auto()
    TOK_PRINT = auto()

    # Identifiers and literals
    TOK_IDENT = auto()
    TOK_NUMBER = auto()

    # Operators
    TOK_ASSIGN = auto()
    TOK_PLUS = auto()
    TOK_MINUS = auto()
    TOK_MUL = auto()
    TOK_DIV = auto()

    TOK_GT = auto()
    TOK_LT = auto()
    TOK_GTE = auto()
    TOK_LTE = auto()
    TOK_EQ = auto()
    TOK_NEQ = auto()

    # Delimiters
    TOK_LPAREN = auto()
    TOK_RPAREN = auto()
    TOK_COLON = auto()

    TOK_EOF = auto()


class Token:
    def __init__(self, type_, value=None):
        self.type = type_
        self.value = value

    def __repr__(self):
        if self.value is not None:
            return f"{self.type.name}({self.value})"
        return f"{self.type.name}"


class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0

        self.token_specification = [
            ("WHITESPACE", r"[ \t\n]+"),
            ("COMMENT", r"\#.*"),

            ("IF", r"\bif\b"),
            ("ELSE", r"\belse\b"),
            ("WHILE", r"\bwhile\b"),
            ("PRINT", r"\bprint\b"),

            ("GTE", r">="),
            ("LTE", r"<="),
            ("EQ", r"=="),
            ("NEQ", r"!="),

            ("GT", r">"),
            ("LT", r"<"),

            ("ASSIGN", r"="),
            ("PLUS", r"\+"),
            ("MINUS", r"-"),
            ("MUL", r"\*"),
            ("DIV", r"/"),

            ("LPAREN", r"\("),
            ("RPAREN", r"\)"),
            ("COLON", r":"),

            ("NUMBER", r"\d+"),
            ("IDENT", r"[a-zA-Z_][a-zA-Z0-9_]*"),
        ]

        self.regex = re.compile(
            "|".join(f"(?P<{name}>{pattern})"
                     for name, pattern in self.token_specification)
        )

    def get_next_token(self):
        while self.pos < len(self.text):
            match = self.regex.match(self.text, self.pos)

            if not match:
                raise Exception(f"Lexical error at position {self.pos}: '{self.text[self.pos]}'")

            self.pos = match.end()
            token_type = match.lastgroup
            lexeme = match.group(token_type)

            if token_type in ("WHITESPACE", "COMMENT"):
                continue

            if token_type == "IF":
                return Token(TokenType.TOK_IF, lexeme)
            if token_type == "ELSE":
                return Token(TokenType.TOK_ELSE, lexeme)
            if token_type == "WHILE":
                return Token(TokenType.TOK_WHILE, lexeme)
            if token_type == "PRINT":
                return Token(TokenType.TOK_PRINT, lexeme)

            if token_type == "IDENT":
                return Token(TokenType.TOK_IDENT, lexeme)
            if token_type == "NUMBER":
                return Token(TokenType.TOK_NUMBER, int(lexeme))

            mapping = {
                "ASSIGN": TokenType.TOK_ASSIGN,
                "PLUS": TokenType.TOK_PLUS,
                "MINUS": TokenType.TOK_MINUS,
                "MUL": TokenType.TOK_MUL,
                "DIV": TokenType.TOK_DIV,
                "GT": TokenType.TOK_GT,
                "LT": TokenType.TOK_LT,
                "GTE": TokenType.TOK_GTE,
                "LTE": TokenType.TOK_LTE,
                "EQ": TokenType.TOK_EQ,
                "NEQ": TokenType.TOK_NEQ,
                "LPAREN": TokenType.TOK_LPAREN,
                "RPAREN": TokenType.TOK_RPAREN,
                "COLON": TokenType.TOK_COLON,
            }

            return Token(mapping[token_type], lexeme)

        return Token(TokenType.TOK_EOF)