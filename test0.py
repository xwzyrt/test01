import pymysql
from flask import Flask, request, jsonify, send_from_directory, g
from flask_cors import CORS
# 图片依赖
import os
from werkzeug.utils import secure_filename
import time
from datetime import datetime
import uuid  # 添加这一行导入uuid模块

# 先创建 Flask 应用
app = Flask(__name__)
CORS(app, resources=r'/*')

# 数据库配置
DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "xwzy2233",
    "database": "biyesheji",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor  # 使用字典游标，方便操作
}

# 配置文件上传 - 使用原始字符串避免转义问题
UPLOAD_FOLDER = r'D:\pythonxiangmu\hongduanceshi\images'  # 头像存储目录
UPLOAD_GOODS = r'D:\pythonxiangmu\hongduanceshi\goods'    #商品图存储目录
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}  # 允许的文件格式

# 确保上传头像目录存在
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
    print(f"创建上传目录: {UPLOAD_FOLDER}")

# 确保上传商品目录存在
if not os.path.exists(UPLOAD_GOODS):
    os.makedirs(UPLOAD_GOODS)
    print(f"创建上传目录: {UPLOAD_GOODS}")

# 获取数据库连接
def get_db():
    if 'db' not in g:
        g.db = pymysql.connect(**DB_CONFIG)
    return g.db

# 获取游标
def get_cursor():
    db = get_db()
    return db.cursor()

# 关闭数据库连接
@app.teardown_appcontext
def close_db(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()
        print("数据库连接已关闭")

#确保文件正确
def allowed_file(filename):
    # 添加调试信息
    print(f"检查文件格式: {filename}")
    result = '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    print(f"检查结果: {result}")
    return result

# 生成唯一商品文件名
def generate_unique_filename(original_filename):
    # 获取文件扩展名
    ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else ''
    # 生成唯一文件名：时间戳 + 随机字符串
    unique_name = f"{int(time.time())}_{uuid.uuid4().hex[:8]}"
    if ext:
        unique_name = f"{unique_name}.{ext}"
    return unique_name

# 测试后端
@app.route('/url', methods=['POST'])
def url():
    if request.method == 'POST':
        username = request.form.get('username')
        print('用户名是' + str(username))
        print("处理逻辑")
        return "返回给前端数据"


# 注册接口
@app.route('/login/add', methods=['POST'])
def login_add():
    cursor = get_cursor()
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = 1
        try:
            cursor.execute(
                'INSERT INTO user(user_name,user_password,user_role) VALUES (%s,%s,%s)',
                (username, password, role))
            get_db().commit()  # 提交给数据库
            print("add a new user successfully!")
            # 返回JSON格式
            return jsonify({
                "code": 1,
                "message": "注册成功",
                "data": None
            })
        except Exception as e:
            print("add a new user failed:", e)
            get_db().rollback()  # 添加失败后回滚
            return jsonify({
                "code": 0,
                "message": "注册失败：" + str(e),
                "data": None
            })


# 登录接口
@app.route('/login/deng', methods=['POST'])
def login_deng():
    cursor = get_cursor()
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        cursor.execute(
            "select id,user_name,user_role,user_url,ctime from user where user_name= %s and user_password= %s "
            "and user_role = %s",
            (username, password, role))
        data = cursor.fetchone()
        if (data != None):
            print("result:", data)
            jsondata = {
                "code": 1,
                "message": "登录成功",
                "data": {
                    "id": str(data['id']),  # 使用字段名访问
                    "username": str(data['user_name']),  # 使用字段名访问
                    "role": str(data['user_role']),  # 使用字段名访问
                    "url": str(data['user_url']) if data['user_url'] else None,  # 处理None值
                    "ctime": str(data['ctime'])  # 使用字段名访问
                }
            }
            return jsonify(jsondata)
        else:
            print("result: NULL")
            jsondata = {}
            return jsonify(jsondata)


# 改头像接口
@app.route('/login/updateAvatar', methods=['POST'])
def login_updateTo():
    cursor = get_cursor()
    if request.method == 'POST':
        try:
            print("=" * 50)
            print("开始处理头像上传请求")

            # 获取用户ID
            user_id = request.form.get('id')
            print(f"用户ID: {user_id}")

            if not user_id:
                return jsonify({"code": 0, "msg": "用户ID不能为空"}), 400

            # 检查是否有文件上传
            if 'avatar' not in request.files:
                print("没有上传文件")
                return jsonify({"code": 0, "msg": "没有上传文件"}), 400

            file = request.files['avatar']
            print(f"原始文件名: {file.filename}")
            print(f"文件类型: {file.content_type}")

            # 如果用户没有选择文件
            if file.filename == '':
                print("文件名为空")
                return jsonify({"code": 0, "msg": "没有选择文件"}), 400

            # 验证文件类型
            if not allowed_file(file.filename):
                print(f"不支持的文件格式: {file.filename}")
                return jsonify({"code": 0, "msg": "不支持的文件格式，请上传图片格式(jpg, png, jpeg, gif, webp)"}), 400

            # 安全处理文件名
            original_filename = secure_filename(file.filename)
            print(f"安全处理后的文件名: {original_filename}")

            # 修复：安全地获取文件扩展名
            if '.' in original_filename:
                file_ext = original_filename.rsplit('.', 1)[1].lower()
            else:
                # 如果没有扩展名，根据文件类型判断
                if file.content_type:
                    if 'jpeg' in file.content_type or 'jpg' in file.content_type:
                        file_ext = 'jpg'
                    elif 'png' in file.content_type:
                        file_ext = 'png'
                    elif 'gif' in file.content_type:
                        file_ext = 'gif'
                    elif 'webp' in file.content_type:
                        file_ext = 'webp'
                    else:
                        file_ext = 'jpg'  # 默认扩展名
                else:
                    file_ext = 'jpg'  # 默认扩展名

            print(f"文件扩展名: {file_ext}")

            # 生成新文件名
            new_filename = f"avatar_{user_id}_{int(time.time())}.{file_ext}"
            print(f"新文件名: {new_filename}")

            # 完整的文件保存路径
            file_path = os.path.join(UPLOAD_FOLDER, new_filename)
            print(f"文件保存路径: {file_path}")

            # 保存文件
            file.save(file_path)
            print("文件保存成功")

            # 生成可访问的URL
            avatar_url = f"/images/{new_filename}"
            print(f"头像URL: {avatar_url}")

            # 先检查用户是否存在
            cursor.execute('SELECT id FROM user WHERE id = %s', (user_id,))
            user = cursor.fetchone()
            print(f"用户查询结果: {user}")

            if not user:
                print(f"用户不存在: {user_id}")
                return jsonify({"code": 0, "msg": "用户不存在"}), 404

            # 更新数据库中的头像URL
            update_sql = 'UPDATE user SET user_url = %s WHERE id = %s'
            update_data = (avatar_url, user_id)
            print(f"执行SQL: {update_sql}")
            print(f"SQL参数: {update_data}")

            cursor.execute(update_sql, update_data)
            get_db().commit()

            print(f"数据库更新成功，影响行数: {cursor.rowcount}")

            # 验证更新结果
            cursor.execute('SELECT user_url FROM user WHERE id = %s', (user_id,))
            updated_user = cursor.fetchone()
            print(f"更新后的头像URL: {updated_user}")

            print(f"User {user_id} avatar updated successfully!")
            print("=" * 50)

            # 返回成功信息和头像URL
            return jsonify({
                "code": 1,
                "msg": "头像更新成功",
                "url": avatar_url
            })

        except Exception as e:
            print("=" * 50)
            print("更新头像失败，错误详情:")
            print(f"错误类型: {type(e).__name__}")
            print(f"错误信息: {str(e)}")
            import traceback
            traceback.print_exc()
            print("=" * 50)

            get_db().rollback()
            return jsonify({
                "code": 0,
                "msg": f"头像更新失败：{str(e)}"
            }), 500

# 头像静态文件访问路由
@app.route('/images/<path:filename>')
def uploaded_file(filename):
    try:
        print(f"请求图片: {filename}")
        return send_from_directory(UPLOAD_FOLDER, filename)
    except Exception as e:
        print(f"获取图片失败: {e}")
        return '', 404


# 改名接口
@app.route('/login/updateName', methods=['POST'])
def login_updateName():
    cursor = get_cursor()
    if request.method == 'POST':
        username = request.form.get('username')
        id = request.form.get('id')
        try:
            cursor.execute('UPDATE user SET user_name = %s WHERE id = %s',
                           (username, id))
            get_db().commit()
            print("update name successfully!")
            return jsonify({
                "code": 1,
                "message": "更新成功",
                "data": {
                    "id": id,
                    "username": username
                }
            })
        except Exception as e:
            print("update name failed:", e)
            get_db().rollback()
            return jsonify({
                "code": 0,
                "message": "更新失败：" + str(e),
                "data": None
            })


# 改密码接口
@app.route('/login/updatePassword', methods=['POST'])
def login_updatePassword():
    cursor = get_cursor()
    if request.method == 'POST':
        password = request.form.get('password')
        id = request.form.get('id')
        try:
            cursor.execute('UPDATE user SET user_password = %s WHERE id = %s',
                           (password, id))
            get_db().commit()
            print("update password successfully!")
            return jsonify({
                "code": 1,
                "message": "更新成功",
                "data": {
                    "id": id,
                    "password": password
                }
            })
        except Exception as e:
            print("update password failed:", e)
            get_db().rollback()
            return jsonify({
                "code": 0,
                "message": "更新失败：" + str(e),
                "data": None
            })


# 上传商品接口
@app.route('/goods/add', methods=['POST'])
def add_goods():
    cursor = get_cursor()
    try:
        # 获取表单数据
        goods_name = request.form.get('goods_name')
        goods_price = request.form.get('goods_price')
        goods_intro = request.form.get('goods_intro')
        user_id = request.form.get('user_id')

        # 获取上传的图片文件
        goods_image = request.files.get('goods_image')

        # 验证必填字段
        if not all([goods_name, goods_price, user_id]):
            return jsonify({
                "code": 0,
                "message": "商品名称、价格和用户ID为必填项"
            })

        # 验证商品价格格式
        try:
            goods_price = float(goods_price)
            if goods_price <= 0:
                return jsonify({
                    "code": 0,
                    "message": "商品价格必须大于0"
                })
        except ValueError:
            return jsonify({
                "code": 0,
                "message": "商品价格格式不正确"
            })

        # 处理商品图片上传
        goods_url = None
        if goods_image and goods_image.filename:
            # 验证文件类型
            if not allowed_file(goods_image.filename):
                return jsonify({
                    "code": 0,
                    "message": "不支持的文件格式，仅支持：png, jpg, jpeg, gif, webp"
                })

            # 生成安全的文件名
            filename = secure_filename(goods_image.filename)
            # 生成唯一文件名避免重名
            unique_filename = generate_unique_filename(filename)

            # 构建保存路径
            file_path = os.path.join(UPLOAD_GOODS, unique_filename)

            # 保存文件
            goods_image.save(file_path)

            # 存储相对路径或URL
            goods_url = f'/goods/{unique_filename}'
            print(f"商品图片已保存: {file_path}")
            print(f"商品图片URL: {goods_url}")

        # 插入数据库 - 去掉class_id参数
        cursor.execute(
            "INSERT INTO goods (goods_name, goods_price, goods_url, goods_intro, user_id, ctime) "
            "VALUES (%s, %s, %s, %s, %s, NOW())",
            (goods_name, goods_price, goods_url, goods_intro, user_id)
        )
        get_db().commit()

        # 获取新插入的商品ID
        goods_id = cursor.lastrowid

        # 返回成功信息
        return jsonify({
            "code": 1,
            "message": "商品上传成功",
            "data": {
                "id": goods_id,
                "goods_name": goods_name,
                "goods_price": str(goods_price),
                "goods_url": goods_url,
                "user_id": user_id
            }
        })

    except Exception as e:
        # 发生错误时回滚事务
        get_db().rollback()
        print(f"上传商品出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": 0,
            "message": f"上传失败：{str(e)}"
        })


# 商品图片静态文件访问路由
@app.route('/goods/<path:filename>')
def get_goods_image(filename):
    """提供商品图片访问"""
    try:
        print(f"请求商品图片: {filename}")
        return send_from_directory(UPLOAD_GOODS, filename)
    except Exception as e:
        print(f"获取商品图片失败: {e}")
        return '', 404


# 获取用户商品列表
@app.route('/goods/user/<int:user_id>', methods=['GET'])
def get_user_goods(user_id):
    cursor = get_cursor()
    try:
        # 修改这里：添加 goods_state 到 SELECT 中
        cursor.execute(
            "SELECT id, goods_name, goods_price, goods_url, goods_intro, class_id, goods_state, ctime "
            "FROM goods WHERE user_id = %s ORDER BY ctime DESC",
            (user_id,)
        )
        goods_list = cursor.fetchall()

        goods_data = []
        for goods in goods_list:
            # 修改这里：添加 goods_state 到返回数据中
            goods_data.append({
                "id": goods['id'],
                "goods_name": goods['goods_name'],
                "goods_price": str(goods['goods_price']),
                "goods_url": goods['goods_url'],
                "goods_intro": goods['goods_intro'],
                "class_id": goods['class_id'],
                "goods_state": goods['goods_state'],  # 添加这一行
                "ctime": str(goods['ctime']) if goods['ctime'] else None
            })

        return jsonify({
            "code": 1,
            "message": "获取成功",
            "data": goods_data
        })

    except Exception as e:
        print(f"获取商品列表出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": 0,
            "message": f"获取失败：{str(e)}"
        })

# 删除商品接口
@app.route('/goods/delete/<int:goods_id>', methods=['DELETE'])
def delete_goods(goods_id):
    cursor = get_cursor()
    try:
        # 先查询商品信息，获取图片路径
        cursor.execute('SELECT goods_url FROM goods WHERE id = %s', (goods_id,))
        goods = cursor.fetchone()

        if not goods:
            return jsonify({
                "code": 0,
                "message": "商品不存在"
            })

        # 删除数据库记录
        cursor.execute('DELETE FROM goods WHERE id = %s', (goods_id,))
        get_db().commit()

        # 如果存在图片，删除图片文件
        if goods[0]:
            try:
                # 从URL中提取文件名
                filename = goods[0].split('/')[-1]
                file_path = os.path.join(UPLOAD_GOODS, filename)
                if os.path.exists(file_path):
                    os.remove(file_path)
                    print(f"已删除图片文件: {file_path}")
            except Exception as e:
                print(f"删除图片文件失败: {e}")
                # 即使图片删除失败，也不影响商品记录的删除

        return jsonify({
            "code": 1,
            "message": "删除成功"
        })

    except Exception as e:
        get_db().rollback()
        print(f"删除商品出错: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"删除失败：{str(e)}"
        })


# 测试数据库连接
@app.route('/test/db', methods=['GET'])
def test_db():
    cursor = get_cursor()
    try:
        cursor.execute('SELECT COUNT(*) as count FROM user')
        result = cursor.fetchone()
        # 修改这里：使用字段名访问
        return jsonify({
            "code": 1,
            "msg": "数据库连接正常",
            "data": {"count": result['count']}
        })
    except Exception as e:
        return jsonify({
            "code": 0,
            "msg": f"数据库连接失败: {str(e)}"
        })


# 获取随机商品列表（排除当前用户发布的商品）- 支持无限加载
@app.route('/goods/random/<int:count>', methods=['GET'])
def get_random_goods(count):
    cursor = get_cursor()
    try:
        # 获取当前用户ID
        current_user_id = request.args.get('current_user_id')
        # 获取偏移量（已经加载了多少条）
        offset = request.args.get('offset', 0, type=int)

        # 构建SQL查询 - 添加 goods_state 字段
        sql = """
            SELECT g.id, g.goods_name, g.goods_price, g.goods_url, 
                   g.goods_intro, g.goods_state, g.ctime,
                   u.id as user_id, u.user_name, u.user_url as avatar_url
            FROM goods g
            LEFT JOIN user u ON g.user_id = u.id
        """

        params = []

        # 如果传入了当前用户ID，排除该用户的商品
        if current_user_id:
            sql += " WHERE g.user_id != %s"
            params.append(current_user_id)

        sql += " ORDER BY RAND() LIMIT %s OFFSET %s"
        params.append(count)
        params.append(offset)

        cursor.execute(sql, params)
        goods_list = cursor.fetchall()

        # 查询总数量（用于判断是否还有更多）
        count_sql = """
            SELECT COUNT(*) as total
            FROM goods g
        """
        count_params = []

        if current_user_id:
            count_sql += " WHERE g.user_id != %s"
            count_params.append(current_user_id)

        cursor.execute(count_sql, count_params)
        total_count = cursor.fetchone()['total']

        # 判断是否还有更多数据
        has_more = (offset + count) < total_count

        goods_data = []
        for goods in goods_list:
            goods_data.append({
                "id": goods['id'],
                "goods_name": goods['goods_name'],
                "goods_price": str(goods['goods_price']),
                "goods_url": goods['goods_url'],
                "goods_intro": goods['goods_intro'],
                "goods_state": goods['goods_state'],
                "ctime": str(goods['ctime']) if goods['ctime'] else None,
                "seller": {
                    "id": goods['user_id'],
                    "name": goods['user_name'],
                    "avatar": goods['avatar_url']
                }
            })

        return jsonify({
            "code": 1,
            "message": "获取成功",
            "data": goods_data,
            "has_more": has_more,  # 是否还有更多数据
            "total": total_count  # 总数量
        })

    except Exception as e:
        print(f"获取随机商品出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": 0,
            "message": f"获取失败：{str(e)}"
        })


# 获取商品详情（修改版）
@app.route('/goods/detail/<int:goods_id>', methods=['GET'])
def get_goods_detail(goods_id):
    cursor = get_cursor()
    try:
        # 查询商品详情，连表查询卖家信息
        cursor.execute("""
            SELECT g.id, g.goods_name, g.goods_price, g.goods_url, 
                   g.goods_intro, g.ctime,
                   u.id as user_id, u.user_name, u.user_url as avatar_url
            FROM goods g
            LEFT JOIN user u ON g.user_id = u.id
            WHERE g.id = %s
        """, (goods_id,))

        goods = cursor.fetchone()

        if not goods:
            return jsonify({
                "code": 0,
                "message": "商品不存在"
            })

        # 获取商品评论 - 从数据库查询真实评论
        cursor.execute("""
            SELECT c.id, c.comment_gut as content, c.comment_grade as rating, c.ctime,
                   u.id as user_id, u.user_name, u.user_url as avatar
            FROM comment c
            LEFT JOIN user u ON c.user_id = u.id
            WHERE c.goods_id = %s
            ORDER BY c.ctime DESC
        """, (goods_id,))

        comments_data = cursor.fetchall()

        # 处理评论数据
        comments = []
        for comment in comments_data:
            comments.append({
                "id": comment['id'],
                "user_name": comment['user_name'] or '匿名用户',
                "avatar": comment['avatar'],
                "content": comment['content'] or '',
                "time": str(comment['ctime']) if comment['ctime'] else None,
                "rating": comment['rating'] or 5,
                "user_id": comment['user_id']
            })

        goods_data = {
            "id": goods['id'],
            "goods_name": goods['goods_name'],
            "goods_price": str(goods['goods_price']),
            "goods_url": goods['goods_url'],
            "goods_intro": goods['goods_intro'],
            "ctime": str(goods['ctime']) if goods['ctime'] else None,
            "seller": {
                "id": goods['user_id'],
                "name": goods['user_name'],
                "avatar": goods['avatar_url']
            },
            "comments": comments
        }

        return jsonify({
            "code": 1,
            "message": "获取成功",
            "data": goods_data
        })

    except Exception as e:
        print(f"获取商品详情出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": 0,
            "message": f"获取失败：{str(e)}"
        })


# 添加评论接口
@app.route('/comment/add', methods=['POST'])
def add_comment():
    cursor = get_cursor()
    try:
        data = request.json
        user_id = data.get('user_id')
        goods_id = data.get('goods_id')
        content = data.get('content', '')
        rating = data.get('rating', 5)

        if not all([user_id, goods_id]):
            return jsonify({
                "code": 0,
                "message": "用户ID和商品ID不能为空"
            })

        if not rating or rating < 1 or rating > 5:
            return jsonify({
                "code": 0,
                "message": "评分必须为1-5星"
            })

        # 检查是否已经评论过
        cursor.execute(
            'SELECT id FROM comment WHERE user_id = %s AND goods_id = %s',
            (user_id, goods_id)
        )
        existing = cursor.fetchone()

        if existing:
            return jsonify({
                "code": 0,
                "message": "您已经评论过该商品"
            })

        # 插入评论
        cursor.execute("""
            INSERT INTO comment (user_id, goods_id, comment_gut, comment_grade, ctime) 
            VALUES (%s, %s, %s, %s, NOW())
        """, (user_id, goods_id, content, rating))

        get_db().commit()

        return jsonify({
            "code": 1,
            "message": "评论成功",
            "data": {
                "comment_id": cursor.lastrowid
            }
        })

    except Exception as e:
        get_db().rollback()
        print(f"添加评论失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": 0,
            "message": f"评论失败：{str(e)}"
        })


# 获取用户的评论列表
@app.route('/comment/user/<int:user_id>', methods=['GET'])
def get_user_comments(user_id):
    cursor = get_cursor()
    try:
        cursor.execute("""
            SELECT c.id, c.comment_gut as content, c.comment_grade as rating, c.ctime,
                   g.id as goods_id, g.goods_name, g.goods_url
            FROM comment c
            LEFT JOIN goods g ON c.goods_id = g.id
            WHERE c.user_id = %s
            ORDER BY c.ctime DESC
        """, (user_id,))

        comments_data = cursor.fetchall()

        comments = []
        for comment in comments_data:
            comments.append({
                "id": comment['id'],
                "content": comment['content'],
                "rating": comment['rating'],
                "time": str(comment['ctime']) if comment['ctime'] else None,
                "goods": {
                    "id": comment['goods_id'],
                    "name": comment['goods_name'],
                    "url": comment['goods_url']
                }
            })

        return jsonify({
            "code": 1,
            "message": "获取成功",
            "data": comments
        })

    except Exception as e:
        print(f"获取用户评论失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"获取失败：{str(e)}"
        })


# 删除评论接口
@app.route('/comment/delete/<int:comment_id>', methods=['DELETE'])
def delete_comment(comment_id):
    cursor = get_cursor()
    try:
        # 检查评论是否存在
        cursor.execute('SELECT id FROM comment WHERE id = %s', (comment_id,))
        if not cursor.fetchone():
            return jsonify({
                "code": 0,
                "message": "评论不存在"
            })

        cursor.execute('DELETE FROM comment WHERE id = %s', (comment_id,))
        get_db().commit()

        return jsonify({
            "code": 1,
            "message": "删除成功"
        })

    except Exception as e:
        get_db().rollback()
        print(f"删除评论失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"删除失败：{str(e)}"
        })


# 获取商品的平均评分
@app.route('/goods/rating/<int:goods_id>', methods=['GET'])
def get_goods_rating(goods_id):
    cursor = get_cursor()
    try:
        cursor.execute("""
            SELECT 
                COUNT(*) as total_count,
                AVG(comment_grade) as avg_rating,
                SUM(CASE WHEN comment_grade = 5 THEN 1 ELSE 0 END) as five_star,
                SUM(CASE WHEN comment_grade = 4 THEN 1 ELSE 0 END) as four_star,
                SUM(CASE WHEN comment_grade = 3 THEN 1 ELSE 0 END) as three_star,
                SUM(CASE WHEN comment_grade = 2 THEN 1 ELSE 0 END) as two_star,
                SUM(CASE WHEN comment_grade = 1 THEN 1 ELSE 0 END) as one_star
            FROM comment 
            WHERE goods_id = %s
        """, (goods_id,))

        result = cursor.fetchone()

        total = result['total_count'] or 0
        avg_rating = round(result['avg_rating'], 1) if result['avg_rating'] else 0

        rating_data = {
            "total_count": total,
            "avg_rating": avg_rating,
            "distribution": {
                "5": result['five_star'] or 0,
                "4": result['four_star'] or 0,
                "3": result['three_star'] or 0,
                "2": result['two_star'] or 0,
                "1": result['one_star'] or 0
            }
        }

        return jsonify({
            "code": 1,
            "message": "获取成功",
            "data": rating_data
        })

    except Exception as e:
        print(f"获取商品评分失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"获取失败：{str(e)}"
        })

# 测试商品上传配置
@app.route('/test/goods-config', methods=['GET'])
def test_goods_config():
    return jsonify({
        "upload_folder": UPLOAD_GOODS,
        "folder_exists": os.path.exists(UPLOAD_GOODS),
        "folder_writable": os.access(UPLOAD_GOODS, os.W_OK) if os.path.exists(UPLOAD_GOODS) else False
    })


# 添加到购物车
@app.route('/cart/add', methods=['POST'])
def add_to_cart():
    cursor = get_cursor()
    try:
        # 获取参数
        user_id = request.json.get('user_id')
        goods_id = request.json.get('goods_id')

        if not all([user_id, goods_id]):
            return jsonify({
                "code": 0,
                "message": "用户ID和商品ID不能为空"
            })

        # 检查商品是否存在
        cursor.execute('SELECT id, goods_name, goods_price, goods_url FROM goods WHERE id = %s', (goods_id,))
        goods = cursor.fetchone()

        if not goods:
            return jsonify({
                "code": 0,
                "message": "商品不存在"
            })

        # 检查是否已经在购物车中
        cursor.execute(
            'SELECT id FROM shopcar WHERE user_id = %s AND good_id = %s',
            (user_id, goods_id)
        )
        existing = cursor.fetchone()

        if existing:
            return jsonify({
                "code": 0,
                "message": "商品已在购物车中"
            })

        # 添加到购物车
        cursor.execute(
            'INSERT INTO shopcar (user_id, good_id, ctime) VALUES (%s, %s, NOW())',
            (user_id, goods_id)
        )
        get_db().commit()

        return jsonify({
            "code": 1,
            "message": "加入购物车成功",
            "data": {
                "cart_id": cursor.lastrowid
            }
        })

    except Exception as e:
        get_db().rollback()
        print(f"添加到购物车失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": 0,
            "message": f"加入购物车失败：{str(e)}"
        })


# 获取用户的购物车列表
@app.route('/cart/list/<int:user_id>', methods=['GET'])
def get_cart_list(user_id):
    cursor = get_cursor()
    try:
        cursor.execute("""
            SELECT 
                s.id as cart_id,
                s.ctime as add_time,
                g.id as goods_id,
                g.goods_name,
                g.goods_price,
                g.goods_url,
                g.goods_intro,
                u.id as seller_id,
                u.user_name as seller_name
            FROM shopcar s
            LEFT JOIN goods g ON s.good_id = g.id
            LEFT JOIN user u ON g.user_id = u.id
            WHERE s.user_id = %s
            ORDER BY s.ctime DESC
        """, (user_id,))

        cart_items = cursor.fetchall()

        cart_list = []
        for item in cart_items:
            # 修改这里：使用字段名访问
            cart_list.append({
                "cart_id": item['cart_id'],
                "add_time": str(item['add_time']) if item['add_time'] else None,
                "goods": {
                    "id": item['goods_id'],
                    "name": item['goods_name'],
                    "price": str(item['goods_price']) if item['goods_price'] else "0.00",
                    "url": item['goods_url'],
                    "intro": item['goods_intro']
                },
                "seller": {
                    "id": item['seller_id'],
                    "name": item['seller_name']
                } if item['seller_id'] else None
            })

        return jsonify({
            "code": 1,
            "message": "获取成功",
            "data": cart_list
        })

    except Exception as e:
        print(f"获取购物车列表失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": 0,
            "message": f"获取失败：{str(e)}"
        })


# 从购物车移除商品
@app.route('/cart/remove/<int:cart_id>', methods=['DELETE'])
def remove_from_cart(cart_id):
    cursor = get_cursor()
    try:
        # 检查购物车项是否存在
        cursor.execute('SELECT id FROM shopcar WHERE id = %s', (cart_id,))
        if not cursor.fetchone():
            return jsonify({
                "code": 0,
                "message": "购物车项不存在"
            })

        # 删除购物车项
        cursor.execute('DELETE FROM shopcar WHERE id = %s', (cart_id,))
        get_db().commit()

        return jsonify({
            "code": 1,
            "message": "移除成功"
        })

    except Exception as e:
        get_db().rollback()
        print(f"移除购物车项失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"移除失败：{str(e)}"
        })


# 清空购物车
@app.route('/cart/clear/<int:user_id>', methods=['DELETE'])
def clear_cart(user_id):
    cursor = get_cursor()
    try:
        cursor.execute('DELETE FROM shopcar WHERE user_id = %s', (user_id,))
        get_db().commit()

        return jsonify({
            "code": 1,
            "message": "清空成功"
        })

    except Exception as e:
        get_db().rollback()
        print(f"清空购物车失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"清空失败：{str(e)}"
        })


# 批量添加到购物车（用于测试）
@app.route('/cart/batch-add', methods=['POST'])
def batch_add_to_cart():
    cursor = get_cursor()
    try:
        data = request.json
        user_id = data.get('user_id')
        goods_ids = data.get('goods_ids', [])

        if not user_id or not goods_ids:
            return jsonify({
                "code": 0,
                "message": "参数错误"
            })

        success_count = 0
        for goods_id in goods_ids:
            try:
                # 检查是否已存在
                cursor.execute(
                    'SELECT id FROM shopcar WHERE user_id = %s AND good_id = %s',
                    (user_id, goods_id)
                )
                if not cursor.fetchone():
                    cursor.execute(
                        'INSERT INTO shopcar (user_id, good_id, ctime) VALUES (%s, %s, NOW())',
                        (user_id, goods_id)
                    )
                    success_count += 1
            except:
                continue

        get_db().commit()

        return jsonify({
            "code": 1,
            "message": f"成功添加 {success_count} 个商品",
            "data": {
                "success_count": success_count
            }
        })

    except Exception as e:
        get_db().rollback()
        print(f"批量添加失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"批量添加失败：{str(e)}"
        })


# 获取用户的收货地址列表
@app.route('/address/list/<int:user_id>', methods=['GET'])
def get_address_list(user_id):
    cursor = get_cursor()
    try:
        cursor.execute("""
            SELECT id, address_gut as address, user_id, ctime 
            FROM address 
            WHERE user_id = %s 
            ORDER BY id DESC
        """, (user_id,))

        addresses = cursor.fetchall()

        # 处理地址数据
        address_list = []
        for addr in addresses:
            address_list.append({
                "id": addr['id'],
                "address": addr['address'],
                "user_id": addr['user_id'],
                "ctime": str(addr['ctime']) if addr['ctime'] else None
            })

        return jsonify({
            "code": 1,
            "message": "获取成功",
            "data": address_list
        })

    except Exception as e:
        print(f"获取地址列表失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"获取失败：{str(e)}"
        })


# 添加收货地址
@app.route('/address/add', methods=['POST'])
def add_address():
    cursor = get_cursor()
    try:
        data = request.json
        user_id = data.get('user_id')
        address = data.get('address')

        if not all([user_id, address]):
            return jsonify({
                "code": 0,
                "message": "用户ID和收货地址不能为空"
            })

        if len(address) > 255:
            return jsonify({
                "code": 0,
                "message": "地址长度不能超过255个字符"
            })

        # 插入新地址
        cursor.execute("""
            INSERT INTO address (user_id, address_gut, ctime) 
            VALUES (%s, %s, NOW())
        """, (user_id, address))

        get_db().commit()

        return jsonify({
            "code": 1,
            "message": "添加成功",
            "data": {
                "id": cursor.lastrowid
            }
        })

    except Exception as e:
        get_db().rollback()
        print(f"添加地址失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"添加失败：{str(e)}"
        })


# 更新收货地址
@app.route('/address/update/<int:address_id>', methods=['PUT'])
def update_address(address_id):
    cursor = get_cursor()
    try:
        data = request.json
        address = data.get('address')

        if not address:
            return jsonify({
                "code": 0,
                "message": "收货地址不能为空"
            })

        # 检查地址是否存在
        cursor.execute('SELECT id FROM address WHERE id = %s', (address_id,))
        if not cursor.fetchone():
            return jsonify({
                "code": 0,
                "message": "地址不存在"
            })

        # 更新地址
        cursor.execute("""
            UPDATE address 
            SET address_gut = %s 
            WHERE id = %s
        """, (address, address_id))

        get_db().commit()

        return jsonify({
            "code": 1,
            "message": "更新成功"
        })

    except Exception as e:
        get_db().rollback()
        print(f"更新地址失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"更新失败：{str(e)}"
        })


# 删除收货地址
@app.route('/address/delete/<int:address_id>', methods=['DELETE'])
def delete_address(address_id):
    cursor = get_cursor()
    try:
        # 检查地址是否存在
        cursor.execute('SELECT id FROM address WHERE id = %s', (address_id,))
        if not cursor.fetchone():
            return jsonify({
                "code": 0,
                "message": "地址不存在"
            })

        # 删除地址
        cursor.execute('DELETE FROM address WHERE id = %s', (address_id,))
        get_db().commit()

        return jsonify({
            "code": 1,
            "message": "删除成功"
        })

    except Exception as e:
        get_db().rollback()
        print(f"删除地址失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"删除失败：{str(e)}"
        })


# 获取单个收货地址详情
@app.route('/address/detail/<int:address_id>', methods=['GET'])
def get_address_detail(address_id):
    cursor = get_cursor()
    try:
        cursor.execute("""
            SELECT id, address_gut as address, user_id, ctime 
            FROM address 
            WHERE id = %s
        """, (address_id,))

        address = cursor.fetchone()

        if not address:
            return jsonify({
                "code": 0,
                "message": "地址不存在"
            })

        return jsonify({
            "code": 1,
            "message": "获取成功",
            "data": {
                "id": address['id'],
                "address": address['address'],
                "user_id": address['user_id'],
                "ctime": str(address['ctime']) if address['ctime'] else None
            }
        })

    except Exception as e:
        print(f"获取地址详情失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"获取失败：{str(e)}"
        })


# 搜索商品接口
@app.route('/goods/search', methods=['GET'])
def search_goods():
    cursor = get_cursor()
    try:
        # 获取搜索关键词
        keyword = request.args.get('keyword', '')
        current_user_id = request.args.get('current_user_id')

        if not keyword:
            return jsonify({
                "code": 0,
                "message": "搜索关键词不能为空"
            })

        # 构建搜索SQL - 添加 goods_state 字段
        sql = """
            SELECT g.id, g.goods_name, g.goods_price, g.goods_url, 
                   g.goods_intro, g.goods_state, g.ctime,
                   u.id as user_id, u.user_name, u.user_url as avatar_url
            FROM goods g
            LEFT JOIN user u ON g.user_id = u.id
            WHERE g.goods_name LIKE %s OR g.goods_intro LIKE %s
        """

        params = [f'%{keyword}%', f'%{keyword}%']

        # 如果传入了当前用户ID，排除该用户的商品
        if current_user_id:
            sql += " AND g.user_id != %s"
            params.append(current_user_id)

        # 按相关度排序（优先匹配商品名称，然后按时间倒序）
        sql += " ORDER BY CASE WHEN g.goods_name LIKE %s THEN 1 ELSE 2 END, g.ctime DESC"
        params.append(f'%{keyword}%')

        cursor.execute(sql, params)
        goods_list = cursor.fetchall()

        goods_data = []
        for goods in goods_list:
            goods_data.append({
                "id": goods['id'],
                "goods_name": goods['goods_name'],
                "goods_price": str(goods['goods_price']),
                "goods_url": goods['goods_url'],
                "goods_intro": goods['goods_intro'],
                "goods_state": goods['goods_state'],  # 添加这一行
                "ctime": str(goods['ctime']) if goods['ctime'] else None,
                "seller": {
                    "id": goods['user_id'],
                    "name": goods['user_name'],
                    "avatar": goods['avatar_url']
                } if goods['user_id'] else None
            })

        return jsonify({
            "code": 1,
            "message": "搜索成功",
            "data": goods_data
        })

    except Exception as e:
        print(f"搜索商品出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": 0,
            "message": f"搜索失败：{str(e)}"
        })


# 创建订单（立即购买）
@app.route('/order/create', methods=['POST'])
def create_order():
    cursor = get_cursor()
    try:
        data = request.json
        user_id = data.get('user_id')
        goods_id = data.get('goods_id')
        address_id = data.get('address_id')

        if not all([user_id, goods_id, address_id]):
            return jsonify({
                "code": 0,
                "message": "用户ID、商品ID和收货地址ID不能为空"
            })

        # 检查商品是否存在
        cursor.execute('SELECT id, goods_name, goods_price, goods_state FROM goods WHERE id = %s', (goods_id,))
        goods = cursor.fetchone()

        if not goods:
            return jsonify({
                "code": 0,
                "message": "商品不存在"
            })

        # 检查商品是否已售出
        if goods['goods_state'] == 1:
            return jsonify({
                "code": 0,
                "message": "商品已售出，无法购买"
            })

        # 获取收货地址
        cursor.execute('SELECT address_gut as address FROM address WHERE id = %s AND user_id = %s',
                      (address_id, user_id))
        address = cursor.fetchone()

        if not address:
            return jsonify({
                "code": 0,
                "message": "收货地址不存在"
            })

        # 创建订单
        cursor.execute("""
            INSERT INTO `order` (user_id, goods_id, order_address, order_state, ctime) 
            VALUES (%s, %s, %s, 0, NOW())
        """, (user_id, goods_id, address['address']))

        # 更新商品状态为已售出
        cursor.execute('UPDATE goods SET goods_state = 1 WHERE id = %s', (goods_id,))

        get_db().commit()

        return jsonify({
            "code": 1,
            "message": "购买成功",
            "data": {
                "order_id": cursor.lastrowid
            }
        })

    except Exception as e:
        get_db().rollback()
        print(f"创建订单失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": 0,
            "message": f"购买失败：{str(e)}"
        })


# 获取用户的订单列表（买家视角）
@app.route('/order/list/<int:user_id>', methods=['GET'])
def get_user_orders(user_id):
    cursor = get_cursor()
    try:
        cursor.execute("""
            SELECT 
                o.id as order_id,
                o.order_address,
                o.order_state,
                o.ctime as order_time,
                g.id as goods_id,
                g.goods_name,
                g.goods_price,
                g.goods_url,
                g.goods_intro,
                u.id as seller_id,
                u.user_name as seller_name,
                u.user_url as seller_avatar
            FROM `order` o
            LEFT JOIN goods g ON o.goods_id = g.id
            LEFT JOIN user u ON g.user_id = u.id
            WHERE o.user_id = %s
            ORDER BY o.ctime DESC
        """, (user_id,))

        orders = cursor.fetchall()

        # 如果没有订单，返回空数组
        if not orders:
            return jsonify({
                "code": 1,
                "message": "获取成功",
                "data": []
            })

        order_list = []
        for order in orders:
            order_list.append({
                "order_id": order['order_id'],
                "order_address": order['order_address'],
                "order_state": order['order_state'],
                "order_time": str(order['order_time']) if order['order_time'] else None,
                "goods": {
                    "id": order['goods_id'],
                    "name": order['goods_name'],
                    "price": str(order['goods_price']) if order['goods_price'] else "0.00",
                    "url": order['goods_url'],
                    "intro": order['goods_intro']
                },
                "seller": {
                    "id": order['seller_id'],
                    "name": order['seller_name'],
                    "avatar": order['seller_avatar']
                } if order['seller_id'] else None
            })

        return jsonify({
            "code": 1,
            "message": "获取成功",
            "data": order_list
        })

    except Exception as e:
        print(f"获取订单列表失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": 0,
            "message": f"获取失败：{str(e)}"
        })


# 获取卖家收到的订单（卖家视角）
@app.route('/order/seller/<int:seller_id>', methods=['GET'])
def get_seller_orders(seller_id):
    cursor = get_cursor()
    try:
        cursor.execute("""
            SELECT 
                o.id as order_id,
                o.order_address,
                o.order_state,
                o.ctime as order_time,
                g.id as goods_id,
                g.goods_name,
                g.goods_price,
                g.goods_url,
                u.id as buyer_id,
                u.user_name as buyer_name,
                u.user_url as buyer_avatar
            FROM `order` o
            LEFT JOIN goods g ON o.goods_id = g.id
            LEFT JOIN user u ON o.user_id = u.id
            WHERE g.user_id = %s
            ORDER BY o.ctime DESC
        """, (seller_id,))

        orders = cursor.fetchall()

        if not orders:
            return jsonify({
                "code": 1,
                "message": "获取成功",
                "data": []
            })

        order_list = []
        for order in orders:
            order_list.append({
                "order_id": order['order_id'],
                "order_address": order['order_address'],
                "order_state": order['order_state'],
                "order_time": str(order['order_time']) if order['order_time'] else None,
                "goods": {
                    "id": order['goods_id'],
                    "name": order['goods_name'],
                    "price": str(order['goods_price']) if order['goods_price'] else "0.00",
                    "url": order['goods_url']
                },
                "buyer": {
                    "id": order['buyer_id'],
                    "name": order['buyer_name'],
                    "avatar": order['buyer_avatar']
                } if order['buyer_id'] else None
            })

        return jsonify({
            "code": 1,
            "message": "获取成功",
            "data": order_list
        })

    except Exception as e:
        print(f"获取卖家订单失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"获取失败：{str(e)}"
        })


# 更新订单状态（发货）
@app.route('/order/update/<int:order_id>', methods=['PUT'])
def update_order_state(order_id):
    cursor = get_cursor()
    try:
        data = request.json
        order_state = data.get('order_state')  # 0未发货，1已发货

        if order_state not in [0, 1]:
            return jsonify({
                "code": 0,
                "message": "订单状态不正确"
            })

        # 检查订单是否存在
        cursor.execute('SELECT id FROM `order` WHERE id = %s', (order_id,))
        if not cursor.fetchone():
            return jsonify({
                "code": 0,
                "message": "订单不存在"
            })

        cursor.execute('UPDATE `order` SET order_state = %s WHERE id = %s', (order_state, order_id))
        get_db().commit()

        return jsonify({
            "code": 1,
            "message": "更新成功"
        })

    except Exception as e:
        get_db().rollback()
        print(f"更新订单失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"更新失败：{str(e)}"
        })


# 确认收货（买家）
@app.route('/order/receipt/<int:order_id>', methods=['PUT'])
def confirm_receipt(order_id):
    cursor = get_cursor()
    try:
        # 检查订单是否存在且状态为已发货(1)
        cursor.execute('SELECT id, order_state FROM `order` WHERE id = %s', (order_id,))
        order = cursor.fetchone()

        if not order:
            return jsonify({
                "code": 0,
                "message": "订单不存在"
            })

        if order['order_state'] != 1:
            return jsonify({
                "code": 0,
                "message": "订单状态不正确，无法确认收货"
            })

        # 更新订单状态为已完成（可以用2表示已完成）
        cursor.execute('UPDATE `order` SET order_state = 2 WHERE id = %s', (order_id,))
        get_db().commit()

        return jsonify({
            "code": 1,
            "message": "确认收货成功"
        })

    except Exception as e:
        get_db().rollback()
        print(f"确认收货失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"确认收货失败：{str(e)}"
        })


# 提醒发货（买家）
@app.route('/order/remind/<int:order_id>', methods=['POST'])
def remind_shipment(order_id):
    cursor = get_cursor()
    try:
        # 检查订单是否存在
        cursor.execute('SELECT id FROM `order` WHERE id = %s', (order_id,))
        if not cursor.fetchone():
            return jsonify({
                "code": 0,
                "message": "订单不存在"
            })

        # 这里可以实现提醒逻辑，比如记录提醒次数或发送通知
        # 简单起见，先返回成功

        return jsonify({
            "code": 1,
            "message": "提醒成功"
        })

    except Exception as e:
        print(f"提醒发货失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"提醒失败：{str(e)}"
        })


# 获取所有非管理员用户列表（管理员专用）
@app.route('/admin/users', methods=['GET'])
def get_all_users():
    cursor = get_cursor()
    try:
        # 获取所有非管理员用户（user_role != 0）且未被封禁的用户也可以显示
        cursor.execute("""
            SELECT id, user_name, user_url, user_role, is_login, ctime 
            FROM user 
            WHERE user_role != 0
            ORDER BY id DESC
        """)

        users = cursor.fetchall()

        user_list = []
        for user in users:
            # 根据user_role判断状态
            status = '正常'
            if user['user_role'] == 3:
                status = '已封禁'

            user_list.append({
                "id": user['id'],
                "username": user['user_name'],
                "avatar": user['user_url'],
                "role": user['user_role'],
                "is_login": user['is_login'],
                "status": status,
                "create_time": str(user['ctime']) if user['ctime'] else None
            })

        return jsonify({
            "code": 1,
            "message": "获取成功",
            "data": user_list
        })

    except Exception as e:
        print(f"获取用户列表失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"获取失败：{str(e)}"
        })


# 封号/解封操作（管理员专用）
@app.route('/admin/ban-user', methods=['POST'])
def ban_user():
    cursor = get_cursor()
    try:
        data = request.json
        user_id = data.get('user_id')
        action = data.get('action')  # 'ban' 封号, 'unban' 解封

        if not user_id:
            return jsonify({
                "code": 0,
                "message": "用户ID不能为空"
            })

        # 检查用户是否存在
        cursor.execute('SELECT id, user_role FROM user WHERE id = %s', (user_id,))
        user = cursor.fetchone()

        if not user:
            return jsonify({
                "code": 0,
                "message": "用户不存在"
            })

        # 不能封禁管理员
        if user['user_role'] == 0:
            return jsonify({
                "code": 0,
                "message": "不能封禁管理员账号"
            })

        if action == 'ban':
            # 封号：设置 user_role = 3
            if user['user_role'] == 3:
                return jsonify({
                    "code": 0,
                    "message": "用户已被封禁"
                })

            cursor.execute('UPDATE user SET user_role = 3 WHERE id = %s', (user_id,))
            get_db().commit()

            return jsonify({
                "code": 1,
                "message": "封号成功",
                "data": {"user_id": user_id, "new_role": 3}
            })

        elif action == 'unban':
            # 解封：恢复为普通用户 role = 1
            if user['user_role'] != 3:
                return jsonify({
                    "code": 0,
                    "message": "用户未被封禁"
                })

            cursor.execute('UPDATE user SET user_role = 1 WHERE id = %s', (user_id,))
            get_db().commit()

            return jsonify({
                "code": 1,
                "message": "解封成功",
                "data": {"user_id": user_id, "new_role": 1}
            })
        else:
            return jsonify({
                "code": 0,
                "message": "无效的操作类型"
            })

    except Exception as e:
        get_db().rollback()
        print(f"操作失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"操作失败：{str(e)}"
        })


# 搜索用户（管理员专用）
@app.route('/admin/search-users', methods=['GET'])
def search_users():
    cursor = get_cursor()
    try:
        keyword = request.args.get('keyword', '')

        if not keyword:
            # 如果没有关键词，返回所有用户
            return get_all_users()

        # 搜索用户名包含关键词的用户
        cursor.execute("""
            SELECT id, user_name, user_url, user_role, is_login, ctime 
            FROM user 
            WHERE user_role != 0 AND user_name LIKE %s
            ORDER BY id DESC
        """, (f'%{keyword}%',))

        users = cursor.fetchall()

        user_list = []
        for user in users:
            status = '正常'
            if user['user_role'] == 3:
                status = '已封禁'

            user_list.append({
                "id": user['id'],
                "username": user['user_name'],
                "avatar": user['user_url'],
                "role": user['user_role'],
                "is_login": user['is_login'],
                "status": status,
                "create_time": str(user['ctime']) if user['ctime'] else None
            })

        return jsonify({
            "code": 1,
            "message": "搜索成功",
            "data": user_list
        })

    except Exception as e:
        print(f"搜索用户失败: {str(e)}")
        return jsonify({
            "code": 0,
            "message": f"搜索失败：{str(e)}"
        })


# 注册管理员账号（管理员专用）
@app.route('/admin/register', methods=['POST'])
def admin_register():
    cursor = get_cursor()
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')

        # 验证参数
        if not username or not password:
            return jsonify({
                "code": 0,
                "message": "用户名和密码不能为空"
            })

        # 验证用户名长度
        if len(username) < 2 or len(username) > 20:
            return jsonify({
                "code": 0,
                "message": "用户名长度必须在2-20个字符之间"
            })

        # 验证密码强度
        if len(password) < 6 or len(password) > 15:
            return jsonify({
                "code": 0,
                "message": "密码长度必须在6-15个字符之间"
            })

        # 检查用户名是否已存在
        cursor.execute('SELECT id FROM user WHERE user_name = %s', (username,))
        existing_user = cursor.fetchone()

        if existing_user:
            return jsonify({
                "code": 0,
                "message": "用户名已存在"
            })

        # 创建管理员账号 (user_role = 0)
        cursor.execute(
            'INSERT INTO user(user_name, user_password, user_role, ctime) VALUES (%s, %s, %s, NOW())',
            (username, password, 0)
        )
        get_db().commit()

        # 获取新创建的用户ID
        new_user_id = cursor.lastrowid

        print(f"管理员账号创建成功: {username}, ID: {new_user_id}")

        return jsonify({
            "code": 1,
            "message": "管理员账号创建成功",
            "data": {
                "id": new_user_id,
                "username": username,
                "role": 0
            }
        })

    except Exception as e:
        get_db().rollback()
        print(f"创建管理员账号失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "code": 0,
            "message": f"创建失败：{str(e)}"
        })

# 接口启动
if __name__ == "__main__":
    try:
        print("启动服务器...")
        print(f"上传目录: {UPLOAD_FOLDER}")
        app.run(host='0.0.0.0', port=8899, debug=True)  # 启动后端接口
    finally:
        # 注意：不再需要在这里关闭数据库连接，因为使用@teardown_appcontext自动关闭
        print("服务器停止")