import copy
import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()
        self.lista_rotte = []
        self.lista_magazzini = []
        self.mappa_magazzini = {}
        self.percorso_migliore = []
        self.peso_minimo = None

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.G.clear()
        self.mappa_magazzini.clear()

        self.lista_magazzini = DAO.get_all_magazzini()
        for m in self.lista_magazzini:
            self.mappa_magazzini[m.id] = m
        self.lista_rotte = DAO.get_rotte_by_year(year)

        for r in self.lista_rotte:
            peso = 0
            distanza = float(r.distanza)
            if r.tipo_strada == "autostrada":
                peso = distanza * 1
            if r.tipo_strada == "statale":
                peso = distanza * 1.5
            if r.tipo_strada == "sterrata":
                peso = distanza * 2
            self.G.add_edge(self.mappa_magazzini[r.id_magazzino1], self.mappa_magazzini[r.id_magazzino2], weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        if self.G.number_of_edges() == 0:
            return None, None
        p_max = -1
        p_min = float("inf")
        for u,v,data in self.G.edges(data=True):
            peso = data["weight"]
            if peso > p_max:
                p_max = peso
            if peso < p_min:
                p_min = peso
        return p_min, p_max

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori = 0
        maggiori = 0
        for u,v,data in self.G.edges(data=True):
            peso = data["weight"]
            if peso < soglia:
                minori += 1
            if peso > soglia:
                maggiori += 1
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    def cammino_minimo_nx(self, soglia):
        grafo = nx.Graph()
        for u,v,data in self.G.edges(data=True):
            peso = data["weight"]
            if peso > soglia:
                grafo.add_edge(u, v, weight=peso)
        if grafo.number_of_edges() < 2:
            return []
        self.peso_minimo = float("inf")
        self.percorso_migliore = []
        for nodo,(distanze, percorsi) in nx.all_pairs_dijkstra(grafo, weight="weight"):
            for target,dist in distanze.items():
                percorso = percorsi[target]
                if len(percorso) >= 3 and dist < self.peso_minimo:
                    self.peso_minimo = dist
                    self.percorso_migliore = percorso
        if not self.percorso_migliore:
            return []
        risultato = []
        for i in range(len(self.percorso_migliore) - 1):
            u = self.percorso_migliore[i]
            v = self.percorso_migliore[i + 1]
            risultato.append((u, v, grafo[u][v]["weight"]))
        return risultato

    def cammino_minimo_ricorsivo(self, soglia):
        grafo = nx.Graph()
        for u, v, data in self.G.edges(data=True):
            peso = data["weight"]
            if peso > soglia:
                grafo.add_edge(u, v, weight=peso)
        if grafo.number_of_edges() < 2:
            return []
        self.peso_minimo = float("inf")
        self.percorso_migliore = []
        for nodo in grafo.nodes():
            self.ricorsione([nodo], 0, grafo)
        if not self.percorso_migliore:
            return []
        risultato = []
        for i in range(len(self.percorso_migliore) - 1):
            u = self.percorso_migliore[i]
            v = self.percorso_migliore[i + 1]
            risultato.append((u, v, grafo[u][v]["weight"]))
        return risultato

    def ricorsione(self, parziale, peso_corrente, grafo):
        if peso_corrente >= self.peso_minimo:
            return
        if len(parziale) >= 3:
            self.peso_minimo = peso_corrente
            self.percorso_migliore = copy.deepcopy(parziale)
            return
        for vicino in grafo.neighbors(parziale[-1]):
            if vicino not in parziale:
                peso_arco = grafo[parziale[-1]][vicino]["weight"]
                parziale.append(vicino)
                nuovo_peso = peso_corrente + peso_arco
                self.ricorsione(parziale, nuovo_peso, grafo)
                parziale.pop()


