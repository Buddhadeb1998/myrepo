from Dbconn import connection
def create_query(query:str,params:tuple=()):
     "this function useing sql query execute only SELECT,INSERT,UPDATE,DELETE"
     con,cursor=connection()
     try:
          cursor.execute(query,params)
          if query.upper().startswith("SELECT"):
               data=cursor.fetchall()
               if data:
                    return str(data)
               else:
                    return "data did not found"
          else:
               con.commit()
               if query.upper().startswith(("UPDATE","DELETE")):
                    if cursor.rowcount==0:
                         return "No matching found"
               return "query execuite successfully"
     except Exception as ex:
          return str(ex)
     