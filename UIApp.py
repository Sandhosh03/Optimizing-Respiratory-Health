
from flask import Flask, request, render_template, send_from_directory
import torchvision
import torch
import torch.nn as nn
import torchvision.transforms as transforms
from PIL import Image
import os
import glob
import cv2
import numpy as np
import sqlite3
database="finals.db"
def createtable():
    conn=sqlite3.connect(database)
    cursor=conn.cursor()
    cursor.execute("create table if not exists register (id integer primary key autoincrement, name text, mail text, password text)")   
    conn.commit()
    conn.close()
createtable()

app = Flask(__name__)

@app.route("/")
@app.route('/register',methods=["GET","POST"])
def register():
    if request.method=="POST":
         name=request.form['name']         
         mail=request.form['mail']         
         password=request.form['password']
         confirm_pass= request.form['confirm_pass']
         if password != confirm_pass:
            return display_popup1(" sorry your password does not match")
         con=sqlite3.connect(database)
         cur=con.cursor()
         cur.execute("SELECT mail FROM register WHERE mail=?", (mail,))
         registered = cur.fetchall()
         if registered:
            return display_popup1 (" your mailid already registered")
         else:   
             cur.execute("insert into register(name, mail, password)values(?,?,?)",(name, mail, password))
             con.commit()
             return render_template('login.html')
    return render_template('register.html')
@app.route('/login',methods = ["GET","POST"])
def login():
    if request.method=="POST":
        mail=request.form['mail']
        password=request.form['password']
        con=sqlite3.connect(database)
        cur=con.cursor()
        cur.execute("select * from register where mail=? and password=?",(mail,password))
        data=cur.fetchone()
        if data is None:
                return "failed"        
        else:  
            con=sqlite3.connect(database)
            cur=con.cursor()
            cur.execute("select *from register where mail=?",(mail,))
            results = cur.fetchone()            
            con.commit()
            title = 'Crop Recommendation'
            return render_template('index1.html', title=title)


        
    return render_template('login.html')

@app.route('/index1',methods =["GET","POST"])
def index1():
    return render_template('index1.html')



@app.route('/index')
def index():
    return render_template('index.html')


@app.route('/home',methods = ["GET","POST"])
def home():
      data= request.files['image']
      print(data)
      image_path = os.path.join('static', 'input.jpg')  
      data.save(image_path)
      model = torchvision.models.vit_b_16()
      
      class_names = ['CANCER','COVID','NORMAL','PNEUMONIA']
      model.heads = nn.Linear(in_features=768, out_features=len(class_names))

      model.load_state_dict(torch.load('model1.pth'))
      model.eval()  

      preprocess = transforms.Compose([transforms.Resize((224, 224)),
          transforms.ToTensor(),
          transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),  # Assuming you used these normalization values during training
      ])

      # Load and preprocess the input image
      input_image_path = 'static/input.jpg'  
      print(input_image_path)
      input_image = Image.open(input_image_path)
      input_tensor = preprocess(input_image)
      print("stage1")
      input_batch = input_tensor.unsqueeze(0)  # Add batch dimension

      # Perform inference
      with torch.no_grad():
          output = model(input_batch)

      # Convert logits to probabilities using softmax
      probabilities = torch.nn.functional.softmax(output[0], dim=0)

      # Get the predicted class index
      predicted_class_index = torch.argmax(probabilities).item()
      predicted_class_label = class_names[predicted_class_index]
      cancerprob=probabilities[0]
      covidprob=probabilities[1]
      normalprob=probabilities[2]
      pneumoniaprob=probabilities[3]
      
      print(predicted_class_label)
      print(predicted_class_index)
    
      #return render_template("predict.html",predicted_class_label=predicted_class_label)
      return render_template("predictTest.html",predicted_class_label=predicted_class_label,cancerprob=cancerprob,covidprob=covidprob,normalprob=normalprob,pneumoniaprob=pneumoniaprob)


     
if __name__ == "__main__":
    app.run(port=800)
