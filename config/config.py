import os

class Config:
    SECRET_KEY = '180803'
    SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:@localhost:3308/university_system'
    SQLALCHEMY_TRACK_MODIFICATIONS = False