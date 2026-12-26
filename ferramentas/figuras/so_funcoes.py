"""Vai buscar as funções de outro script sem o correr: só importações, funções, classes e os valores pedidos."""
import ast
def carregar(caminho, valores=()):
    arvore = ast.parse(open(caminho, encoding='utf-8').read())
    def serve(n):
        if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef)): return True
        return isinstance(n, ast.Assign) and any(isinstance(a, ast.Name) and a.id in valores for t in n.targets for a in ast.walk(t))
    arvore.body = [n for n in arvore.body if serve(n)]
    return compile(arvore, caminho, 'exec')
