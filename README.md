# ClimbAI - 攀岩技术AI分析助手

> 通过摄像头实时分析攀岩动作，帮助攀岩爱好者快速发现技术问题，提升攀岩水平。

![Platform](https://img.shields.io/badge/platform-微信小程序-blue)
![AI](https://img.shields.io/badge/AI-Pose%20Estimation-green)
![License](https://img.shields.io/badge/license-MIT-yellow)

## 项目简介

ClimbAI 是一款基于 AI 姿态估计（Pose Estimation）技术的攀岩辅助分析工具。用户通过小程序摄像头录制攀岩过程，系统会自动分析动作，并给出技术改进建议。

### 核心功能

- **实时姿态检测**：通过摄像头捕捉攀岩者的身体姿态
- **动作分析**：分析重心、脚法、手法、身体角度等关键指标
- **技术评分**：对攀岩技术进行多维度评分
- **问题诊断**：自动识别常见技术问题并给出改进建议
- **历史记录**：保存分析记录，追踪技术进步

### 技术栈

| 组件 | 技术 |
|------|------|
| 前端 | 微信小程序（WXML/WXSS/JS） |
| 后端 | Python Flask + FastAPI |
| AI模型 | MediaPipe Pose / MoveNet |
| 姿态分析 | 自定义规则引擎 + 角度计算 |
| 数据库 | SQLite / MySQL |

## 快速开始

### 环境要求

- Python 3.9+
- 微信开发者工具
- Node.js 16+（可选，用于工具脚本）

### 1. 克隆项目

```bash
git clone https://github.com/your-username/climb-ai.git
cd climb-ai
```

### 2. 后端部署

```bash
cd server
pip install -r requirements.txt
python app.py
```

后端服务将在 `http://localhost:5000` 启动。

### 3. 小程序配置

1. 用微信开发者工具打开 `miniprogram/` 目录
2. 在 `utils/config.js` 中配置后端API地址
3. 编译运行

### 4. 模型配置

```bash
# 下载 MediaPipe Pose 模型（首次运行自动下载）
python server/services/pose_estimator.py
```

## 项目结构

```
climb-ai/
├── README.md                          # 项目说明
├── docs/                              # 文档
│   ├── architecture.md                # 架构设计
│   ├── api.md                         # API文档
│   └── deployment.md                  # 部署指南
├── miniprogram/                       # 微信小程序前端
│   ├── app.js                         # 小程序入口
│   ├── app.json                       # 小程序配置
│   ├── app.wxss                       # 全局样式
│   ├── pages/
│   │   ├── index/                     # 首页
│   │   ├── camera/                    # 拍摄/录制页
│   │   ├── analysis/                  # 分析结果页
│   │   ├── history/                   # 历史记录页
│   │   └── profile/                   # 个人中心
│   ├── components/                    # 自定义组件
│   │   ├── skeleton-viewer/           # 骨骼姿态可视化
│   │   ├── score-radar/               # 评分雷达图
│   │   └── problem-card/              # 问题卡片
│   └── utils/
│       ├── api.js                     # API请求封装
│       ├── config.js                  # 配置文件
│       └── util.js                    # 工具函数
├── server/                            # 后端服务
│   ├── app.py                         # Flask主应用
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py                  # API路由
│   │   └── middleware.py              # 中间件
│   ├── services/
│   │   ├── pose_estimator.py          # 姿态估计服务
│   │   ├── technique_analyzer.py      # 技术分析引擎
│   │   ├── angle_calculator.py        # 关节角度计算
│   │   └── report_generator.py        # 分析报告生成
│   ├── models/
│   │   └── database.py                # 数据库模型
│   ├── config/
│   │   └── settings.py                # 配置文件
│   └── requirements.txt               # Python依赖
├── assets/                            # 资源文件
│   └── images/                        # 示例图片
└── LICENSE                            # 开源协议
```

## 分析维度

ClimbAI 从以下 6 个维度分析攀岩技术：

### 1. 重心控制（Center of Gravity）
- 身体重心是否在支撑面内
- 重心移动是否平稳
- 臀部位置是否合理

### 2. 脚法（Footwork）
- 是否准确踩点
- 脚部发力是否正确
- 是否过度依赖手臂力量

### 3. 手法（Handwork）
- 抓点方式是否正确
- 手臂是否过度弯曲
- 是否合理利用休息姿势

### 4. 身体姿态（Body Position）
- 是否保持三点固定
- 身体是否贴近岩壁
- 是否有不必要的扭转

### 5. 动态动作（Dynamic Movement）
- 动态动作的时机
- 跳跃/伸手的准确性
- 落点控制

### 6. 效率（Efficiency）
- 动作是否流畅
- 是否有多余动作
- 体力分配是否合理

## 评分体系

每个维度采用 0-100 分制：

| 分数 | 等级 | 说明 |
|------|------|------|
| 90-100 | S | 专业水平 |
| 80-89 | A | 优秀 |
| 70-79 | B | 良好 |
| 60-69 | C | 合格 |
| 0-59 | D | 需要改进 |

## 常见问题识别

系统可识别以下常见技术问题：

- **重心过高**：臀部抬得太高，导致脚部压力不足
- **手臂过度弯曲**：应该伸直手臂利用骨骼支撑
- **脚尖踩点不准**：踩点位置不准确，影响稳定性
- **身体离壁太远**：身体远离岩壁，增加手臂负担
- **三点固定缺失**：移动时没有保持三点接触
- **过度动态动作**：不必要的跳跃，浪费体力
- **呼吸不规律**：紧张时屏住呼吸

## 贡献指南

欢迎贡献代码、提交Issue或建议！

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m 'Add your feature'`
4. 推送分支：`git push origin feature/your-feature`
5. 提交 Pull Request

## 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

## 联系方式

- 项目主页：https://github.com/your-username/climb-ai
- 问题反馈：https://github.com/your-username/climb-ai/issues
- 邮箱：your-email@example.com

---

**岩行中国，用科技助力每一次攀登！**
