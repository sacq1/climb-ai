# API 接口文档

## 基础信息

- 基础URL: `http://localhost:5000/api`
- 请求格式: JSON / multipart/form-data
- 响应格式: JSON

## 接口列表

### 1. 健康检查

```
GET /api/health
```

**响应：**
```json
{
  "status": "ok",
  "timestamp": "2026-04-30T12:00:00"
}
```

### 2. 单张图片分析

```
POST /api/analyze/image
```

**请求方式一：文件上传**
```
Content-Type: multipart/form-data

file: 图片文件
```

**请求方式二：Base64**
```json
{
  "base64": "data:image/jpeg;base64,/9j/4AAQ..."
}
```

**成功响应：**
```json
{
  "success": true,
  "data": {
    "id": "abc12345",
    "analysis": {
      "total_score": 75.5,
      "scores": {
        "center_of_gravity": 80.0,
        "footwork": 70.0,
        "handwork": 75.0,
        "body_position": 80.0,
        "dynamic_movement": 85.0,
        "efficiency": 65.0
      },
      "problems": [
        {
          "type": "ARM_OVERBENDING",
          "name": "手臂过度弯曲",
          "description": "手臂弯曲过多，消耗大量体力",
          "suggestion": "尽量伸直手臂，利用骨骼支撑体重",
          "severity": "high",
          "confidence": 0.85
        }
      ],
      "angles": {
        "left_elbow": 120.5,
        "right_elbow": 95.3,
        "left_knee": 160.2,
        "right_knee": 155.8
      },
      "positions": {
        "left_arm": "bent",
        "right_arm": "bent",
        "left_leg": "straight",
        "right_leg": "straight",
        "center_of_gravity": "normal"
      }
    },
    "annotated_image": "data:image/jpeg;base64,..."
  }
}
```

**失败响应：**
```json
{
  "success": false,
  "message": "未检测到人体姿态，请确保全身在画面中"
}
```

### 3. 视频分析

```
POST /api/analyze/video
```

**请求：**
```
Content-Type: multipart/form-data

file: 视频文件
interval: 帧间隔（可选，默认5）
```

**成功响应：**
```json
{
  "success": true,
  "data": {
    "id": "def67890",
    "video_info": {
      "fps": 30.0,
      "total_frames": 300,
      "duration": 10.0,
      "analyzed_frames": 60
    },
    "summary": {
      "total_score": 72.3,
      "scores": {
        "center_of_gravity": 75.0,
        "footwork": 68.0,
        "handwork": 72.0,
        "body_position": 78.0,
        "dynamic_movement": 80.0,
        "efficiency": 62.0
      },
      "grade": "B",
      "problems_summary": [
        {
          "type": "ARM_OVERBENDING",
          "name": "手臂过度弯曲",
          "description": "...",
          "suggestion": "...",
          "frequency": 25,
          "percentage": 41.7,
          "severity": "high"
        }
      ],
      "improvements": [...],
      "frame_count": 60
    },
    "sample_frames": [
      "data:image/jpeg;base64,...",
      "data:image/jpeg;base64,..."
    ]
  }
}
```

### 4. 实时分析（快速单帧）

```
POST /api/analyze/realtime
```

**请求：**
```json
{
  "base64": "data:image/jpeg;base64,...",
  "frame_id": 1
}
```

**成功响应：**
```json
{
  "success": true,
  "detected": true,
  "data": {
    "score": 75.5,
    "scores": {
      "center_of_gravity": 80.0,
      "footwork": 70.0,
      "handwork": 75.0,
      "body_position": 80.0,
      "dynamic_movement": 85.0,
      "efficiency": 65.0
    },
    "problems_count": 2,
    "frame_id": 1
  }
}
```

### 5. 获取分析记录

```
GET /api/records?page=1&per_page=20
```

### 6. 获取单条记录

```
GET /api/records/{record_id}
```

### 7. 删除记录

```
DELETE /api/records/{record_id}
```

## 错误码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |
