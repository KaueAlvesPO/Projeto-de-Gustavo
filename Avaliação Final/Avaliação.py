from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple

# ==========================
# Estruturas de Dados básicas
# ==========================
class Stack:
    def __init__(self):
        self._data: List[Any] = []
    def push(self, item: Any) -> None:
        self._data.append(item)
    def pop(self) -> Any:
        if not self._data:
            raise IndexError("Pilha vazia")
        return self._data.pop()
    def peek(self) -> Any:
        if not self._data:
            return None
        return self._data[-1]
    def empty(self) -> bool:
        return len(self._data) == 0

class Queue:
    def __init__(self):
        self._data: List[Any] = []
    def enqueue(self, item: Any) -> None:
        self._data.append(item)
    def dequeue(self) -> Any:
        if not self._data:
            raise IndexError("Fila vazia")
        return self._data.pop(0)
    def peek(self) -> Any:
        if not self._data:
            return None
        return self._data[0]
    def empty(self) -> bool:
        return len(self._data) == 0
    def __len__(self):
        return len(self._data)
    def __iter__(self):
        return iter(self._data)

# ==========================
# Modelo de domínio
# ==========================
@dataclass
class Livro:
    codigo: int
    titulo: str
    autor: str
    ano: int
    exemplares: int
    fila_espera: Queue = field(default_factory=Queue)

    def __str__(self) -> str:
        fila_info = f"[{', '.join(list(self.fila_espera))}]" if len(self.fila_espera) else "[]"
        return (f"Código: {self.codigo} | Título: {self.titulo} | Autor: {self.autor} | "
                f"Ano: {self.ano} | Disponíveis: {self.exemplares} | Fila: {fila_info}")

# ==========================
# Algoritmos de Ordenação (implementações próprias)
# ==========================

def insertion_sort_por_titulo(livros: List[Livro]) -> List[Livro]:
    arr = livros[:]  # cópia
    for i in range(1, len(arr)):
        chave = arr[i]
        j = i - 1
        while j >= 0 and arr[j].titulo.lower() > chave.titulo.lower():
            arr[j+1] = arr[j]
            j -= 1
        arr[j+1] = chave
    return arr

def bubble_sort_por_ano(livros: List[Livro]) -> List[Livro]:
    arr = livros[:]
    n = len(arr)
    trocou = True
    while trocou:
        trocou = False
        for i in range(0, n-1):
            if arr[i].ano > arr[i+1].ano:
                arr[i], arr[i+1] = arr[i+1], arr[i]
                trocou = True
        n -= 1  # otimização: maior elemento vai para o final
    return arr

def merge_sort_por_codigo(livros: List[Livro]) -> List[Livro]:
    arr = livros[:]
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort_por_codigo(arr[:mid])
    right = merge_sort_por_codigo(arr[mid:])
    return _merge_por_codigo(left, right)

def _merge_por_codigo(left: List[Livro], right: List[Livro]) -> List[Livro]:
    i = j = 0
    result: List[Livro] = []
    while i < len(left) and j < len(right):
        if left[i].codigo <= right[j].codigo:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

# ==========================
# Algoritmos de Busca (implementações próprias)
# ==========================

def buscar_por_titulo(livros: List[Livro], termo: str) -> List[Livro]:
    termo_low = termo.strip().lower()
    resultado: List[Livro] = []
    for livro in livros:
        if termo_low in livro.titulo.lower():
            resultado.append(livro)
    return resultado

def buscar_por_codigo(livros: List[Livro], codigo: int) -> Optional[Livro]:
    for livro in livros:
        if livro.codigo == codigo:
            return livro
    return None

# ==========================
# Biblioteca (repositório + regras de negócio)
# ==========================
class Biblioteca:
    def __init__(self):
        self._livros: Dict[int, Livro] = {}
        self._historico: Stack = Stack()  # pilha de ações para undo

    # ---------- Utilidades ----------
    def _lista_livros(self) -> List[Livro]:
        return list(self._livros.values())

    def existe_codigo(self, codigo: int) -> bool:
        return codigo in self._livros

    # ---------- Cadastro ----------
    def cadastrar_livro(self, codigo: int, titulo: str, autor: str, ano: int, exemplares: int) -> None:
        if self.existe_codigo(codigo):
            raise ValueError(f"Já existe livro com código {codigo}.")
        self._livros[codigo] = Livro(codigo, titulo, autor, ano, exemplares)
        self._historico.push(("cadastro", {"codigo": codigo}))

    # ---------- Listagem + Ordenação ----------
    def listar(self, criterio: str = "titulo") -> List[Livro]:
        livros = self._lista_livros()
        criterio = criterio.lower()
        if criterio == "titulo":
            return insertion_sort_por_titulo(livros)
        elif criterio == "ano":
            return bubble_sort_por_ano(livros)
        elif criterio == "codigo":
            return merge_sort_por_codigo(livros)
        else:
            raise ValueError("Critério inválido. Use: titulo | ano | codigo")

    # ---------- Busca ----------
    def buscar_titulo(self, termo: str) -> List[Livro]:
        return buscar_por_titulo(self._lista_livros(), termo)

    def buscar_codigo(self, codigo: int) -> Optional[Livro]:
        return buscar_por_codigo(self._lista_livros(), codigo)

    # ---------- Empréstimos / Devoluções / Fila ----------
    def entrar_na_fila(self, codigo: int, nome: str) -> None:
        livro = self.buscar_codigo(codigo)
        if not livro:
            raise ValueError("Livro não encontrado.")
        livro.fila_espera.enqueue(nome)
        self._historico.push(("fila_add", {"codigo": codigo, "nome": nome}))

    def emprestar(self, codigo: int, cliente: Optional[str] = None) -> None:
        livro = self.buscar_codigo(codigo)
        if not livro:
            raise ValueError("Livro não encontrado.")
        # Regra: se há fila de espera, o próximo da fila tem prioridade
        if not livro.fila_espera.empty():
            proximo = livro.fila_espera.peek()
            if cliente is None:
                raise ValueError(f"Há fila de espera. Atenda primeiro: {proximo}.")
            if cliente != proximo:
                raise ValueError(f"Próximo da fila é {proximo}. Empréstimo negado.")
            # Atende fila
            livro.fila_espera.dequeue()
            # histórico da remoção da fila, para possível undo
            self._historico.push(("fila_pop", {"codigo": codigo, "nome": cliente}))
        if livro.exemplares <= 0:
            raise ValueError("Sem exemplares disponíveis. Use a opção de entrar na fila.")
        livro.exemplares -= 1
        self._historico.push(("emprestimo", {"codigo": codigo}))

    def atender_proximo_da_fila(self, codigo: int) -> None:
        livro = self.buscar_codigo(codigo)
        if not livro:
            raise ValueError("Livro não encontrado.")
        if livro.fila_espera.empty():
            raise ValueError("Não há ninguém na fila de espera.")
        proximo = livro.fila_espera.peek()
        self.emprestar(codigo, cliente=proximo)

    def devolver(self, codigo: int) -> None:
        livro = self.buscar_codigo(codigo)
        if not livro:
            raise ValueError("Livro não encontrado.")
        livro.exemplares += 1
        self._historico.push(("devolucao", {"codigo": codigo}))
        # Design de escolha: NÃO autoatender fila na devolução.
        # O operador pode usar "Atender próximo da fila" conscientemente.

    # ---------- Desfazer ----------
    def desfazer(self) -> str:
        if self._historico.empty():
            return "Nada a desfazer."
        acao, dados = self._historico.pop()
        if acao == "cadastro":
            codigo = dados["codigo"]
            # Remover cadastro (se existir)
            if codigo in self._livros:
                del self._livros[codigo]
            return f"Desfeito: cadastro do livro {codigo} removido."
        elif acao == "emprestimo":
            codigo = dados["codigo"]
            livro = self._livros.get(codigo)
            if livro:
                livro.exemplares += 1
            return f"Desfeito: empréstimo do livro {codigo}."
        elif acao == "devolucao":
            codigo = dados["codigo"]
            livro = self._livros.get(codigo)
            if livro and livro.exemplares > 0:
                livro.exemplares -= 1
                return f"Desfeito: devolução do livro {codigo}."
            else:
                return "Não foi possível desfazer a devolução."
        elif acao == "fila_add":
            codigo, nome = dados["codigo"], dados["nome"]
            livro = self._livros.get(codigo)
            if livro:
                # Remover a primeira ocorrência do nome na fila (se houver)
                try:
                    idx = list(livro.fila_espera).index(nome)
                    # reconstruir fila sem o elemento idx
                    nova = Queue()
                    for i, item in enumerate(livro.fila_espera):
                        if i != idx:
                            nova.enqueue(item)
                    livro.fila_espera = nova
                    return f"Desfeito: entrada de '{nome}' na fila do livro {codigo}."
                except ValueError:
                    return "Não foi possível desfazer a entrada na fila."
        elif acao == "fila_pop":
            # recolocar a pessoa no início da fila
            codigo, nome = dados["codigo"], dados["nome"]
            livro = self._livros.get(codigo)
            if livro:
                nova = Queue()
                nova.enqueue(nome)
                for item in livro.fila_espera:
                    nova.enqueue(item)
                livro.fila_espera = nova
                return f"Desfeito: remoção de '{nome}' da fila do livro {codigo}."
        return "Ação desconhecida — nada desfeito."

    # ---------- Utilitário de demonstração ----------
    def popular_exemplo(self) -> None:
        exemplos = [
            (101, "Estruturas de Dados em Python", "Ana Souza", 2020, 3),
            (55,  "Algoritmos: Teoria e Prática", "João Lima", 2018, 2),
            (78,  "Introdução à Programação", "Maria Alves", 2015, 1),
            (200, "Banco de Dados Modernos", "Carlos Pinto", 2022, 4),
            (150, "Padrões de Projeto", "Erica Dias", 2012, 2),
        ]
        for c,t,a,ano,e in exemplos:
            if not self.existe_codigo(c):
                self.cadastrar_livro(c,t,a,ano,e)

# ==========================
# Interface de Linha de Comando (CLI)
# ==========================

def menu():
    print("\n===== Sistema de Biblioteca =====")
    print("1) Cadastrar livro")
    print("2) Listar livros (ordenar)")
    print("3) Buscar por título")
    print("4) Buscar por código")
    print("5) Emprestar livro")
    print("6) Devolver livro")
    print("7) Entrar na fila de espera")
    print("8) Atender próximo da fila")
    print("9) Desfazer última ação (undo)")
    print("10) Popular com dados de exemplo")
    print("0) Sair")


def ler_int(msg: str) -> int:
    while True:
        try:
            return int(input(msg))
        except ValueError:
            print("Digite um número inteiro válido.")


def executar_cli():
    bib = Biblioteca()
    while True:
        menu()
        opc = input("Escolha uma opção: ").strip()
        try:
            if opc == "1":
                codigo = ler_int("Código (inteiro): ")
                titulo = input("Título: ").strip()
                autor = input("Autor: ").strip()
                ano = ler_int("Ano de publicação: ")
                exemplares = ler_int("Número de exemplares: ")
                bib.cadastrar_livro(codigo, titulo, autor, ano, exemplares)
                print("✔ Livro cadastrado!")
            elif opc == "2":
                print("Critérios: titulo | ano | codigo")
                crit = input("Ordenar por: ").strip().lower()
                livros = bib.listar(crit)
                if not livros:
                    print("Nenhum livro cadastrado.")
                else:
                    print("\n--- Lista de Livros ---")
                    for lv in livros:
                        print(lv)
            elif opc == "3":
                termo = input("Parte do título: ")
                res = bib.buscar_titulo(termo)
                if not res:
                    print("Nenhum livro encontrado.")
                else:
                    for lv in res:
                        print(lv)
            elif opc == "4":
                codigo = ler_int("Código do livro: ")
                lv = bib.buscar_codigo(codigo)
                print(lv if lv else "Livro não encontrado.")
            elif opc == "5":
                codigo = ler_int("Código do livro: ")
                nome = input("Nome do cliente (obrigatório se houver fila): ").strip() or None
                bib.emprestar(codigo, cliente=nome)
                print("✔ Empréstimo registrado!")
            elif opc == "6":
                codigo = ler_int("Código do livro: ")
                bib.devolver(codigo)
                print("✔ Devolução registrada!")
            elif opc == "7":
                codigo = ler_int("Código do livro: ")
                nome = input("Nome do cliente: ").strip()
                bib.entrar_na_fila(codigo, nome)
                print("✔ Cliente inserido na fila!")
            elif opc == "8":
                codigo = ler_int("Código do livro: ")
                bib.atender_proximo_da_fila(codigo)
                print("✔ Próximo da fila atendido com empréstimo!")
            elif opc == "9":
                msg = bib.desfazer()
                print(msg)
            elif opc == "10":
                bib.popular_exemplo()
                print("✔ Biblioteca populada com exemplos!")
            elif opc == "0":
                print("Até mais!")
                break
            else:
                print("Opção inválida.")
        except Exception as e:
            print(f"Erro: {e}")

if __name__ == "__main__":
    executar_cli()