from database.DB_connect import DBConnect
from model.rotta import Rotta
from model.magazzino import Magazzino

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """

    @staticmethod
    def get_all_magazzini():
        conn = DBConnect.get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """ SELECT * 
                        FROM magazzino"""
        cursor.execute(query)
        result = []
        for row in cursor:
            magazzino = Magazzino(**row)
            result.append(magazzino)
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_rotte_by_year(year):
        conn = DBConnect.get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """ SELECT * 
                    FROM rotta 
                    WHERE anno <= %s """
        cursor.execute(query, (year,))
        result = []
        for row in cursor:
            rotta = Rotta(**row)
            result.append(rotta)
        cursor.close()
        conn.close()
        return result
