# DDP 像素风网站

一个极简风格的像素风网站，为"呆呆破22岁生日快乐"而设计，整体色调以低饱和度蓝色为主，辅以黑白灰进行搭配。

## 功能特性

### 用户系统
- 用户注册与登录功能
- 个人专属界面
- 支持上传多种内容格式（视频、图片、音频、文字）
- 内容公开状态切换

### 内容展示
- 首页展示公开内容
- 公共内容聚合页
- 个人页面内容管理（删除功能）

### 互动功能
- 评论系统
- 点赞功能
- 回复功能
- 内容置顶功能

### 管理后台
- 管理员查看全量数据
- 内容删除与置顶操作

### 视觉设计
- 像素风格小动画
- 融入耳机、乐器、钢琴、音符等像素化元素
- 高级简约的视觉效果

## 技术栈

- **后端**：Flask
- **数据库**：SQLite
- **前端**：HTML、CSS、JavaScript

## 安装与运行

### 前提条件

确保您已安装Python 3.6或更高版本。

### 安装步骤

1. 克隆或下载此项目

2. 安装依赖包
   
   ```bash
   pip install -r requirements.txt
   ```

3. 运行应用
   
   ```bash
   python app.py
   ```

4. 打开浏览器访问 `http://localhost:5000`

## 管理员账户

系统默认创建管理员账户：
- 用户名：admin
- 密码：admin123

## 项目结构

```
├── app.py                # 主应用程序文件
├── requirements.txt      # 项目依赖
├── .gitignore            # Git忽略文件配置
├── templates/            # HTML模板文件
│   ├── base.html         # 基础模板
│   ├── home.html         # 首页
│   ├── register.html     # 注册页面
│   ├── login.html        # 登录页面
│   ├── profile.html      # 个人主页
│   ├── upload.html       # 上传页面
│   ├── content_detail.html # 内容详情页
│   └── admin_dashboard.html # 管理员后台
└── static/               # 静态资源文件
    ├── css/              # CSS样式文件
    ├── js/               # JavaScript文件
    └── uploads/          # 上传文件存储目录
```

## 注意事项

- 上传文件大小限制为16MB
- 支持的图片格式：png, jpg, jpeg, gif
- 支持的视频格式：mp4, webm, ogg
- 支持的音频格式：mp3, wav, ogg

## 许可证

MIT