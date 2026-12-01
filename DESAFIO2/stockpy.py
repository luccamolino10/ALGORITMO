# StockPy - Desafio 2 - Tema 3 - Etapas 1 e 2
# Sistema de gerenciamento de estoque e vendas
from decimal import Decimal, InvalidOperation

PERIODOS = ['Manhã', 'Tarde', 'Noite', 'Madrugada']
ZERO = Decimal('0')


def moeda(valor):
    return 'R$ ' + f'{valor:,.2f}'.replace(',', '_').replace('.', ',').replace('_', '.')


def texto(mensagem):
    while True:
        valor = input(mensagem).strip()
        if valor:
            return valor
        print('Campo obrigatório.')


def inteiro(mensagem, minimo=0, maximo=None):
    while True:
        try:
            valor = int(input(mensagem))
            if valor >= minimo and (maximo is None or valor <= maximo):
                return valor
        except ValueError:
            pass
        print('Quantidade ou opção inválida. Informe um inteiro válido.')


def preco():
    while True:
        try:
            valor = Decimal(input('Preço unitário: R$ ').strip().replace(',', '.'))
            if valor.is_finite() and valor > 0:
                return valor
        except InvalidOperation:
            pass
        print('Preço inválido. Informe um valor positivo.')


def buscar_produto(produtos, codigo):
    """Recebe a lista e o código; retorna o produto ou None."""
    for p in produtos:
        if p['codigo'] == codigo:
            return p
    return None


def selecionar(produtos):
    p = buscar_produto(produtos, texto('Código do produto: '))
    if p is None:
        print('Produto não encontrado.')
    return p


def verificar_estoque(p):
    """Retorna a classificação do estoque do produto."""
    if p['estoque'] == 0:
        return 'SEM ESTOQUE'
    elif p['estoque'] <= p['minimo']:
        return 'ESTOQUE BAIXO'
    return 'ESTOQUE ADEQUADO'


def cadastrar_produto(produtos):
    codigo = texto('Código: ')
    if buscar_produto(produtos, codigo) is not None:
        print('Código duplicado. Cadastro impedido.')
        return
    produtos.append({'codigo': codigo, 'nome': texto('Nome: '),
                     'categoria': texto('Categoria: '), 'preco': preco(),
                     'estoque': inteiro('Quantidade inicial: '),
                     'minimo': inteiro('Estoque mínimo: '), 'vendidas': 0})
    print('Produto cadastrado com sucesso!')


def mostrar_produto(p):
    print(f"Código: {p['codigo']} | Produto: {p['nome']} | Categoria: {p['categoria']}")
    print(f"Preço unitário: {moeda(p['preco'])} | Quantidade atual: {p['estoque']} | Estoque mínimo: {p['minimo']}")
    print(f"Situação: {verificar_estoque(p)} | Unidades vendidas: {p['vendidas']}")


def listar_produtos(produtos):
    if not produtos:
        print('Nenhum produto cadastrado.')
    for p in produtos:
        mostrar_produto(p)
        print('-' * 40)


def consultar_produto(produtos):
    p = selecionar(produtos)
    if p is not None:
        mostrar_produto(p)


def registrar_entrada(produtos):
    p = selecionar(produtos)
    if p is None:
        return
    quantidade = inteiro('Quantidade de entrada: ', 1)
    anterior = p['estoque']
    p['estoque'] += quantidade
    print(f"Estoque anterior: {anterior} | Entrada: {quantidade} | Novo saldo: {p['estoque']}")


def registrar_venda(produtos, vendas):
    """Atualiza estoque e registra uma operação com preço e categoria históricos."""
    p = selecionar(produtos)
    if p is None:
        return
    q = inteiro('Quantidade da venda: ', 1)
    if q > p['estoque']:
        print('Estoque insuficiente. Venda impedida.')
        return
    for i, periodo in enumerate(PERIODOS, 1):
        print(f'{i} - {periodo}')
    periodo = inteiro('Período comercial: ', 1, 4) - 1
    total = p['preco'] * q
    vendas.append({'codigo': p['codigo'], 'categoria': p['categoria'],
                   'quantidade': q, 'periodo': periodo, 'total': total})
    p['estoque'] -= q
    p['vendidas'] += q
    print('VENDA REALIZADA')
    print(f"Produto: {p['nome']}\nQuantidade: {q}\nPreço unitário: {moeda(p['preco'])}\nValor total: {moeda(total)}\nEstoque restante: {p['estoque']}")


def alertas(produtos):
    return [p for p in produtos if p['estoque'] <= p['minimo']]


def listar_estoque_baixo(produtos):
    if not alertas(produtos):
        print('Não existem produtos em situação de alerta.')
    for p in alertas(produtos):
        print(f"{p['codigo']} - {p['nome']} | Atual: {p['estoque']} | Mínimo: {p['minimo']} | {verificar_estoque(p)}")


def indicadores(vendas):
    """Retorna faturamento, unidades e ticket médio a partir das operações."""
    faturamento = sum((v['total'] for v in vendas), ZERO)
    unidades = sum(v['quantidade'] for v in vendas)
    return faturamento, unidades, faturamento / len(vendas) if vendas else ZERO


def resumo_vendas(produtos, vendas):
    f, u, t = indicadores(vendas)
    print(f'Total de produtos: {len(produtos)}\nTotal de vendas: {len(vendas)}\nUnidades vendidas: {u}\nFaturamento: {moeda(f)}\nTicket médio: {moeda(t)}\nProdutos em alerta: {len(alertas(produtos))}')
    if not vendas:
        print('Nenhuma venda realizada.')


def alterar_produto(produtos):
    p = selecionar(produtos)
    if p is None:
        return
    while True:
        print('1 - Nome\n2 - Categoria\n3 - Preço\n4 - Estoque mínimo\n0 - Finalizar alteração')
        match input('Opção: ').strip():
            case '1': p['nome'] = texto('Novo nome: ')
            case '2': p['categoria'] = texto('Nova categoria: ')
            case '3': p['preco'] = preco()
            case '4': p['minimo'] = inteiro('Novo estoque mínimo: ')
            case '0': return
            case _: 
                print('Opção inválida.')
                continue
        print('Cadastro atualizado.')


def excluir_produto(produtos, vendas):
    p = selecionar(produtos)
    if p is None:
        return
    if any(v['codigo'] == p['codigo'] for v in vendas):
        print('Exclusão impedida: produto com histórico de vendas.')
        return
    if input('Confirma exclusão? (S/N): ').strip().lower() == 's':
        produtos.remove(p)
        print('Produto excluído.')
    else:
        print('Exclusão cancelada.')


def construir_matriz(produtos, vendas):
    """Retorna matriz de listas aninhadas, na ordem dos produtos cadastrados."""
    matriz = [[0, 0, 0, 0] for p in produtos]
    indices = {p['codigo']: i for i, p in enumerate(produtos)}
    for v in vendas:
        matriz[indices[v['codigo']]][v['periodo']] += v['quantidade']
    return matriz


def totais_periodos(matriz):
    return [sum(linha[i] for linha in matriz) for i in range(4)]


def visualizar_matriz(produtos, vendas):
    matriz = construir_matriz(produtos, vendas)
    if not produtos:
        print('Nenhum produto cadastrado.')
    print(f"{'Código':<15}{'Manhã':>10}{'Tarde':>10}{'Noite':>10}{'Madrugada':>12}{'Total':>10}")
    for i, linha in enumerate(matriz):
        print(f"{produtos[i]['codigo']:<15}" + ''.join(f'{n:>10}' if j != 3 else f'{n:>12}' for j, n in enumerate(linha)) + f'{sum(linha):>10}')
    totais = totais_periodos(matriz)
    print(f"{'TOTAL':<15}{totais[0]:>10}{totais[1]:>10}{totais[2]:>10}{totais[3]:>12}{sum(totais):>10}")


def faturamento_produto(p, vendas):
    return sum((v['total'] for v in vendas if v['codigo'] == p['codigo']), ZERO)


def ordenar_vendidos(produtos):
    return sorted([p for p in produtos if p['vendidas'] > 0], key=lambda p: (-p['vendidas'], p['nome'].casefold(), p['codigo']))


def valor_estoque(produtos):
    return sum((p['preco'] * p['estoque'] for p in produtos), ZERO)


def analise_estatistica(produtos, vendas):
    f, u, t = indicadores(vendas)
    print(f'Faturamento total: {moeda(f)}\nTotal de unidades vendidas: {u}\nTicket médio: {moeda(t)}\nValor do estoque: {moeda(valor_estoque(produtos))}')
    if not vendas:
        print('Nenhuma venda realizada.')
        return
    ranking = ordenar_vendidos(produtos)
    menor = min(ranking, key=lambda p: (p['vendidas'], p['nome'].casefold(), p['codigo']))
    print(f"Produto mais vendido: {ranking[0]['nome']} ({ranking[0]['vendidas']} unidades)")
    print(f"Produto menos vendido: {menor['nome']} ({menor['vendidas']} unidades)")
    print(f"Maior venda: {moeda(max(v['total'] for v in vendas))}\nMenor venda: {moeda(min(v['total'] for v in vendas))}")


def ranking_produtos(produtos, vendas):
    ranking = ordenar_vendidos(produtos)
    if not ranking:
        print('Nenhum produto vendido.')
    for i, p in enumerate(ranking, 1):
        print(f"{i}º | {p['codigo']} | {p['nome']} | {p['categoria']} | {p['vendidas']} unidades | {moeda(faturamento_produto(p, vendas))}")


def buscar_produto_recursivo(produtos, codigo, indice=0):
    """Busca pelo código a partir do índice; retorna produto ou None."""
    # Caso-base: fim da lista ou produto encontrado.
    if indice >= len(produtos):
        return None
    if produtos[indice]['codigo'] == codigo:
        return produtos[indice]
    return buscar_produto_recursivo(produtos, codigo, indice + 1)


def comparar_buscas(produtos):
    codigo = texto('Código: ')
    convencional = buscar_produto(produtos, codigo)
    recursiva = buscar_produto_recursivo(produtos, codigo)
    print('Busca convencional:', convencional if convencional is not None else 'None')
    print('Busca recursiva:', recursiva if recursiva is not None else 'None')
    print('Resultados iguais:', convencional == recursiva)


def calcular_valor_estoque_recursivo(produtos, indice=0):
    """Retorna a soma dos valores do estoque a partir do índice informado."""
    if indice >= len(produtos):
        return ZERO
    p = produtos[indice]
    # Cada chamada soma o valor de um produto ao retorno da próxima.
    return p['preco'] * p['estoque'] + calcular_valor_estoque_recursivo(produtos, indice + 1)


def relatorio_consolidado(produtos, vendas):
    resumo_vendas(produtos, vendas)
    print(f"Quantidade de categorias: {len(set(p['categoria'] for p in produtos))}")
    print(f"Unidades disponíveis: {sum(p['estoque'] for p in produtos)}")
    print(f'Valor estimado do estoque: {moeda(valor_estoque(produtos))}')
    if not vendas:
        print('Produto mais vendido: sem vendas\nProduto com maior faturamento: sem vendas\nCategoria com maior faturamento: sem vendas\nPeríodo com mais vendas: sem vendas')
        return
    ranking = ordenar_vendidos(produtos)
    maior = min(ranking, key=lambda p: (-faturamento_produto(p, vendas), p['nome'].casefold(), p['codigo']))
    categorias = {}
    for v in vendas:
        c = v['categoria']
        categorias[c] = categorias.get(c, ZERO) + v['total']
    categoria = min(categorias, key=lambda c: (-categorias[c], c.casefold(), c))
    totais = totais_periodos(construir_matriz(produtos, vendas))
    periodo = totais.index(max(totais))
    print(f"Produto mais vendido: {ranking[0]['nome']} ({ranking[0]['vendidas']} unidades)")
    print(f"Produto com maior faturamento: {maior['nome']} ({moeda(faturamento_produto(maior, vendas))})")
    print(f'Categoria com maior faturamento: {categoria} ({moeda(categorias[categoria])})')
    print(f'Período com mais unidades vendidas: {PERIODOS[periodo]} ({totais[periodo]})')


def exibir_menu():
    print('''\n========================================
STOCKPY | MENU PRINCIPAL
1 - Cadastrar produto
2 - Listar produtos
3 - Consultar produto
4 - Registrar entrada no estoque
5 - Registrar venda
6 - Consultar produtos com estoque baixo
7 - Consultar resumo de vendas
8 - Alterar cadastro de produto
9 - Excluir produto
10 - Visualizar matriz de vendas
11 - Consultar análise estatística
12 - Consultar ranking de produtos
13 - Realizar busca recursiva
14 - Calcular valor do estoque por recursão
15 - Gerar relatório consolidado
0 - Encerrar aplicação
========================================''')


def main():
    # Listas mantidas em memória durante a execução.
    produtos = []
    vendas = []
    while True:
        exibir_menu()
        match input('Informe a opção desejada: ').strip():
            case '1': cadastrar_produto(produtos)
            case '2': listar_produtos(produtos)
            case '3': consultar_produto(produtos)
            case '4': registrar_entrada(produtos)
            case '5': registrar_venda(produtos, vendas)
            case '6': listar_estoque_baixo(produtos)
            case '7': resumo_vendas(produtos, vendas)
            case '8': alterar_produto(produtos)
            case '9': excluir_produto(produtos, vendas)
            case '10': visualizar_matriz(produtos, vendas)
            case '11': analise_estatistica(produtos, vendas)
            case '12': ranking_produtos(produtos, vendas)
            case '13': comparar_buscas(produtos)
            case '14': print('Valor do estoque:', moeda(calcular_valor_estoque_recursivo(produtos)))
            case '15': relatorio_consolidado(produtos, vendas)
            case '0':
                print('Aplicação encerrada.')
                break
            case _: print('Opção inválida.')


if __name__ == '__main__':
    main()
