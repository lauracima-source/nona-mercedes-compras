"""Ordenamiento por selección. `clave` dice por qué ordenar, por ejemplo: lambda c: c.numero"""


def ordenar_por_seleccion(elementos, clave):
    lista = list(elementos)  # copio para no tocar la original
    for i in range(len(lista) - 1):
        # busco el menor de la parte que falta ordenar
        menor = i
        for j in range(i + 1, len(lista)):
            if clave(lista[j]) < clave(lista[menor]):
                menor = j
        # lo pongo en su lugar
        lista[i], lista[menor] = lista[menor], lista[i]
    return lista
