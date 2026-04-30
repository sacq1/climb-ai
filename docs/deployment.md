# 部署指南

## 本地开发环境

### 1. 后端部署

```bash
# 进入后端目录
cd server

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
python app.py
```

后端将在 `http://localhost:5000` 启动。

### 2. 小程序配置

1. 下载并安装 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)
2. 打开微信开发者工具，导入 `miniprogram/` 目录
3. 在 `miniprogram/utils/config.js` 中配置后端地址：

```javascript
module.exports = {
  apiBaseUrl: 'http://localhost:5000/api',
};
```

4. 点击"编译"运行小程序

### 3. 模型说明

首次运行时，MediaPipe Pose 模型会自动下载。如果网络问题，可以手动下载：

```bash
# 模型会自动下载到 ~/.cache/mediapipe/ 目录
python -c "import mediapipe; print(mediapipe.__version__)"
```

## 生产环境部署

### 后端部署（推荐使用 Gunicorn）

```bash
cd server
pip install gunicorn

# 启动生产服务器
gunicorn -w 4 -b 0.0.0.0:5000 app:create_app()
```

### 使用 Docker 部署

```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY server/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server/ .

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:create_app()"]
```

```bash
# 构建镜像
docker build -t climb-ai-server .

# 运行容器
docker run -d -p 5000:5000 --name climb-ai climb-ai-server
```

### Nginx 配置

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /api {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        client_max_body_size 50M;
    }
}
```

## 小程序发布

1. 在 `miniprogram/utils/config.js` 中将 API 地址改为生产环境地址
2. 在微信公众平台配置服务器域名（request 合法域名）
3. 使用微信开发者工具上传代码
4. 在微信公众平台提交审核

## 注意事项

### 小程序域名配置

在微信公众平台 → 开发管理 → 服务器域名中添加：
- request 合法域名：`https://your-domain.com`

### HTTPS

生产环境必须使用 HTTPS，小程序只允许 HTTPS 请求。

### 文件大小限制

- 图片上传：最大 50MB
- 视频上传：建议压缩后上传，最大 50MB

### 性能优化

- 视频分析时建议降低分辨率（720p 即可）
- 实时分析模式下降低帧率（2-3fps 即可）
- 使用 CDN 加速静态资源
