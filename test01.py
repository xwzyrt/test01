import pymysql
from flask import Flask, request, jsonify
from flask_cors import CORS

#数据库连接
db = pymysql.connect(host="127.0.0.1",user="root",password="xwzy2233",database="myfrist")
#cursor保存数据库的指针
cursor = db.cursor()

#后端服务的启动
app=Flask(__name__)
CORS(app, resources=r'/*')

'''def func():#定义函数方法
    if request.method == "POST":#判断是否为post请求
        username = request.form.get('username')#get里面放的是前端提供的参数名，后端经量保持一致
        print("收到用户名"+str(username))
        print('\n执行一些操作\n')
        return "返回给前端做处理"
'''
#打印登录表
@app.route('/login/list',methods=['POST'])#后端接口的入口，/url后端接口路径，可自定义
def login_list():
    if request.method == "POST":
        cursor.execute("SELECT id,username,role,ctime FROM login")# cursor.execute用来执行mysql的语句
        data = cursor.fetchall()#用data来接受cursor返回的数据，fetchall就是接受所有返回数据
        temp = {}  #逐行处理这个二维数组
        result = [] #集成temp的数据
        if(data!=None):
            for i in data:
                temp["id"]=i[0]
                temp["username"] = i[1]
                temp["role"] = i[2]
                temp["ctime"] = i[3]
                result.append(temp.copy()) #集成temp的数据，用copy是temp是指向的内存地址它会让返回结果一样
            return jsonify(result) #以json的形式返回
        else:
            print("result: NULL")
            return jsonify([]) #数据为空，返回一个空数组

#登录验证
@app.route('/login/login',methods=['POST'])
def login_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        cursor.execute("select id,username,role,ctime from login where username= %s and password= %s",
                       (username,password))
        data = cursor.fetchone()
        if (data != None):
            print("result:", data)
            jsondata = {
                "code": 1,
                "message": "登录成功",
                "data": {
                    "id": str(data[0]), "username": str(data[1]),
                    "role": str(data[2]), "ctime": str(data[3])}
                }
            return jsonify(jsondata)
        else:
            print("result: NULL")
            jsondata = {}
            return jsonify(jsondata)

#向login表中增加数据
@app.route('/login/add',methods=['POST'])#后端接口的入口，/url后端接口路径，可自定义
def login_add():
    if request.method == "POST":
        username = request.form.get('username') # request.form从前端表单里面拿数据，get是拿到数据，里面填的要拿的前端数据名
        password = request.form.get('password')
        role = request.form.get('role')
        try:#防止添加失败，放在try语句中
            cursor.execute("INSERT INTO login(username, password, role) VALUES (%s, %s, %s)",
                           (username, password, role))  # 参数单独传递，自动处理类型和转义
            db.commit()#提交，这样操作才能生效
            print("add success")
            return {"code": 1, "message": "注册成功"}
        except Exception as e:#出现错误
            print("add a new user failed :",e)#e是错误原因
            print(username,password,role)
            db.rollback() #进行操作回滚
            return {"code": -1, "message": f"注册失败: {str(e)}"}
#删除用户
@app.route('/login/del',methods=['POST'])#后端接口的入口，/url后端接口路径，可自定义
def login_del():
    if request.method == "POST":
       id = request.form.get('id')
       try:#防止添加失败，放在try语句中
            cursor.execute("delete from login where id="+str(id))
            db.commit()
            print("delete success")
            return "1"
       except Exception as e:
            print("delete a new user failed :",e)
            db.rollback()
            return "-1"
#改变密码
@app.route('/login/update',methods=['POST'])#后端接口的入口，/url后端接口路径，可自定义
def login_update():
    if request.method == "POST":
       id = request.form.get('id')
       password = request.form.get('password')
       try:#防止添加失败，放在try语句中
            cursor.execute("update login set password=\""+str(password)+"\" where id="+str(id))
            db.commit()
            print("update success")
            return "1"
       except Exception as e:
            print("update a new user failed :",e)
            db.rollback()
            return "-1"





if __name__ == "__main__":
    app.run(host='0.0.0.0',port=8899)#启动后端接口，对8899监听，得到前端的数据则调上方的代码
    db.close()#断开数据库的连接
    print("Good bye!")