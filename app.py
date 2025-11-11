from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tourism.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


# 数据库模型定义
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class TravelGuide(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    user = db.relationship('User', backref='travel_guides')


class Hotel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    stars = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(300))


class RoomType(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hotel_id = db.Column(db.Integer, db.ForeignKey('hotel.id'), nullable=False)
    type_name = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text)
    hotel = db.relationship('Hotel', backref='room_types')


class HotelBooking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    room_type_id = db.Column(db.Integer, db.ForeignKey('room_type.id'), nullable=False)
    check_in = db.Column(db.Date, nullable=False)
    check_out = db.Column(db.Date, nullable=False)
    guests = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref='bookings')
    room_type = db.relationship('RoomType', backref='bookings')



class Bill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('hotel_booking.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_status = db.Column(db.String(20), default='unpaid')
    payment_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    booking = db.relationship('HotelBooking', backref='bill')


class HotelReview(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    hotel_id = db.Column(db.Integer, db.ForeignKey('hotel.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# 创建数据库表
with app.app_context():
    db.create_all()

    # 添加示例数据
    if not Hotel.query.first():
        # 添加示例酒店
        hotel1 = Hotel(
            name="豪华度假酒店",
            address="北京市朝阳区某某路123号",
            phone="010-12345678",
            stars=5,
            description="五星级豪华度假酒店，提供优质服务",
            image_url="https://via.placeholder.com/400x300/3498db/ffffff?text=豪华酒店"
        )
        hotel2 = Hotel(
            name="海滨观景酒店",
            address="青岛市海滨路456号",
            phone="0532-87654321",
            stars=4,
            description="四星级海滨酒店，海景房视野极佳",
            image_url="https://via.placeholder.com/400x300/2980b9/ffffff?text=海滨酒店"
        )
        db.session.add(hotel1)
        db.session.add(hotel2)
        db.session.commit()

        # 添加示例房间类型
        room1 = RoomType(
            hotel_id=1,
            type_name="标准间",
            price=399.0,
            description="舒适标准间，配备基本设施"
        )
        room2 = RoomType(
            hotel_id=1,
            type_name="豪华套房",
            price=899.0,
            description="豪华套房，配备独立客厅和按摩浴缸"
        )
        room3 = RoomType(
            hotel_id=2,
            type_name="海景房",
            price=599.0,
            description="海景房，可欣赏美丽海景"
        )
        db.session.add(room1)
        db.session.add(room2)
        db.session.add(room3)
        db.session.commit()

        # 添加示例旅游攻略
        guide1 = TravelGuide(
            title="北京故宫游玩全攻略",
            location="北京",
            content="故宫是中国明清两代的皇家宫殿，旧称紫禁城，位于北京中轴线的中心。故宫以三大殿为中心，占地面积72万平方米，建筑面积约15万平方米，有大小宫殿七十多座，房屋九千余间。故宫于明成祖永乐四年（1406年）开始建设，以南京故宫为蓝本营建，到永乐十八年（1420年）建成...",
            image_url="https://via.placeholder.com/400x300/e74c3c/ffffff?text=故宫攻略",
            user_id=1
        )
        guide2 = TravelGuide(
            title="青岛海滨度假指南",
            location="青岛",
            content="青岛是一座美丽的海滨城市，以啤酒和海鲜闻名。这里有着优美的海岸线、欧式建筑和丰富的海洋文化。推荐景点包括栈桥、八大关、崂山、金沙滩等...",
            image_url="https://via.placeholder.com/400x300/2ecc71/ffffff?text=青岛攻略",
            user_id=1
        )
        db.session.add(guide1)
        db.session.add(guide2)
        db.session.commit()


# 主页路由
@app.route('/')
def index():
    # 获取轮播图信息
    carousel_images = [
        {'url': '/static/images/carousel1.jpg', 'title': '探索世界'},
        {'url': '/static/images/carousel2.jpg', 'title': '豪华酒店'},
        {'url': '/static/images/carousel3.jpg', 'title': '美食之旅'}
    ]

    # 获取最新旅游攻略
    latest_guides = TravelGuide.query.order_by(TravelGuide.created_at.desc()).limit(3).all()

    # 获取推荐酒店
    featured_hotels = Hotel.query.order_by(Hotel.stars.desc()).limit(3).all()

    return render_template('index.html',
                           carousel_images=carousel_images,
                           latest_guides=latest_guides,
                           featured_hotels=featured_hotels)


# 登录路由
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash('登录成功!', 'success')
            return redirect(url_for('index'))
        else:
            flash('用户名或密码错误!', 'error')

    return render_template('login.html')


# 注册路由
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if password != confirm_password:
            flash('两次输入的密码不一致!', 'error')
            return render_template('register.html')

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('用户名已存在!', 'error')
            return render_template('register.html')

        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password)

        db.session.add(new_user)
        db.session.commit()

        flash('注册成功，请登录!', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/admin/room-type/<int:room_type_id>/delete')
def delete_room_type(room_type_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    room_type = RoomType.query.get_or_404(room_type_id)
    db.session.delete(room_type)
    db.session.commit()

    flash('房间类型删除成功!', 'success')
    return redirect(url_for('admin_room_types'))

# 退出登录
@app.route('/logout')
def logout():
    session.clear()
    flash('您已成功退出登录!', 'success')
    return redirect(url_for('index'))


# 旅游攻略页面
@app.route('/travel-guides')
def travel_guides():
    guides = TravelGuide.query.all()
    return render_template('travel_guides.html', guides=guides)


# 攻略详情页
@app.route('/travel-guide/<int:guide_id>')
def travel_guide_detail(guide_id):
    guide = TravelGuide.query.get_or_404(guide_id)
    return render_template('travel_guide_detail.html', guide=guide)


# 酒店列表页
@app.route('/hotels')
def hotels():
    hotels_list = Hotel.query.all()
    return render_template('hotels.html', hotels=hotels_list)


# 酒店详情页
@app.route('/hotel/<int:hotel_id>')
def hotel_detail(hotel_id):
    hotel = Hotel.query.get_or_404(hotel_id)
    room_types = RoomType.query.filter_by(hotel_id=hotel_id).all()
    reviews = HotelReview.query.filter_by(hotel_id=hotel_id).all()

    return render_template('hotel_detail.html',
                           hotel=hotel,
                           room_types=room_types,
                           reviews=reviews)



# 酒店预订
@app.route('/hotel/<int:hotel_id>/book', methods=['POST'])
def book_hotel(hotel_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    room_type_id = request.form.get('room_type_id')
    check_in = request.form.get('check_in')
    check_out = request.form.get('check_out')
    guests = request.form.get('guests')

    # 计算总价
    room_type = RoomType.query.get(room_type_id)
    check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
    check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
    nights = (check_out_date - check_in_date).days
    total_price = room_type.price * nights

    new_booking = HotelBooking(
        user_id=session['user_id'],
        room_type_id=room_type_id,
        check_in=check_in_date,
        check_out=check_out_date,
        guests=guests,
        total_price=total_price
    )

    db.session.add(new_booking)
    db.session.commit()

    # 创建账单
    new_bill = Bill(
        booking_id=new_booking.id,
        amount=total_price
    )

    db.session.add(new_bill)
    db.session.commit()

    flash('预订成功!', 'success')
    return redirect(url_for('booking_confirmation', booking_id=new_booking.id))


# 预订确认页面
@app.route('/booking/<int:booking_id>/confirmation')
def booking_confirmation(booking_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    booking = HotelBooking.query.get_or_404(booking_id)

    # 确保用户只能查看自己的订单
    if booking.user_id != session['user_id']:
        flash('无权访问此订单!', 'error')
        return redirect(url_for('index'))

    return render_template('booking_confirmation.html', booking=booking)


# 用户账单页面
@app.route('/bills')
def user_bills():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # 获取用户的所有订单
    bookings = HotelBooking.query.filter_by(user_id=session['user_id']).all()
    booking_ids = [booking.id for booking in bookings]

    # 获取这些订单的账单
    bills = Bill.query.filter(Bill.booking_id.in_(booking_ids)).all()

    return render_template('bills.html', bills=bills)


# 支付账单
@app.route('/bill/<int:bill_id>/pay')
def pay_bill(bill_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    bill = Bill.query.get_or_404(bill_id)

    # 确保用户只能支付自己的账单
    booking = HotelBooking.query.get(bill.booking_id)
    if booking.user_id != session['user_id']:
        flash('无权操作此账单!', 'error')
        return redirect(url_for('index'))

    bill.payment_status = 'paid'
    bill.payment_date = datetime.utcnow()

    # 更新订单状态
    booking.status = 'confirmed'

    db.session.commit()

    flash('支付成功!', 'success')
    return redirect(url_for('user_bills'))


# 管理员路由 - 酒店管理
@app.route('/admin/hotels')
def admin_hotels():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    hotels_list = Hotel.query.all()
    return render_template('admin/hotels.html', hotels=hotels_list)


# 管理员路由 - 房间类型管理
@app.route('/admin/room-types')
def admin_room_types():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    room_types = RoomType.query.all()
    hotels = Hotel.query.all()

    return render_template('admin/room_types.html',
                           room_types=room_types,
                           hotels=hotels)


# 添加房间类型
@app.route('/admin/room-type/add', methods=['POST'])
def add_room_type():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    hotel_id = request.form.get('hotel_id')
    type_name = request.form.get('type_name')
    price = request.form.get('price')
    description = request.form.get('description')

    new_room_type = RoomType(
        hotel_id=hotel_id,
        type_name=type_name,
        price=price,
        description=description
    )

    db.session.add(new_room_type)
    db.session.commit()

    flash('房间类型添加成功!', 'success')
    return redirect(url_for('admin_room_types'))

# 404 错误处理 - 页面未找到
@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.run(debug=True)
