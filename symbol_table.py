# symbol_table.py
from enum import Enum, auto

class SymbolKind(Enum):
    VARIABLE = auto()

class Symbol:
    def __init__(self, name, line=None):
        self.name = name
        self.line = line
        self.initialized = False
        self.type = "number"  # All variables are numeric
    
    def __repr__(self):
        return f"Symbol({self.name}, initialized={self.initialized}, line={self.line})"

class SymbolTable:
    def __init__(self):
        self.symbols = {}
        self.scopes = [{}]  # Stack of scopes (list of dicts)
        self.errors = []
    
    def enter_scope(self):
        """Enter a new scope (for future extension)"""
        self.scopes.append({})
    
    def exit_scope(self):
        """Exit current scope (for future extension)"""
        if len(self.scopes) > 1:
            self.scopes.pop()
    
    def declare(self, name, line=None):
        """Declare a variable in the current scope"""
        current_scope = self.scopes[-1]
        
        if name in current_scope:
            self.errors.append(f"Semantic Error at line {line}: Variable '{name}' already declared in this scope")
            return False
        
        symbol = Symbol(name, line)
        current_scope[name] = symbol
        return True
    
    def lookup(self, name):
        """Look up a variable in all scopes"""
        # Search from innermost to outermost scope
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None
    
    def is_declared(self, name):
        """Check if variable is declared in any scope"""
        return self.lookup(name) is not None
    
    def set_initialized(self, name, line=None):
        """Mark a variable as initialized (assigned a value)"""
        symbol = self.lookup(name)
        if symbol:
            symbol.initialized = True
            return True
        else:
            self.errors.append(f"Semantic Error at line {line}: Cannot initialize undeclared variable '{name}'")
            return False
    
    def is_initialized(self, name, line=None):
        """Check if a variable has been initialized"""
        symbol = self.lookup(name)
        if not symbol:
            self.errors.append(f"Semantic Error at line {line}: Variable '{name}' used but not declared")
            return False
        if not symbol.initialized:
            self.errors.append(f"Semantic Error at line {line}: Variable '{name}' used before initialization")
            return False
        return True
    
    def has_errors(self):
        return len(self.errors) > 0
    
    def print_errors(self):
        for error in self.errors:
            print(error)