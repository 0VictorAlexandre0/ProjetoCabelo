class Config:
    SQLALCHEMY_DATABASE_URI = "postgresql+psycopg://adm:1234@localhost/bdprojeto"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    SECRET_KEY = "chave-secreta-do-projeto"

    "banco de dados usado"
    "postgresql://          adm      :1234   @localhost  /bdprojeto"
    "postgresql://          usuario  :senha  @servidor   /nome_do_banco"
    