const api = require('../../utils/api');

Page({
  data: {
    analyzing: false,
    isRealtime: false,
    result: null,
    dimensions: [],
    cameraReady: false,
  },

  onLoad() {
    this.ctx = null;
    this.realtimeTimer = null;
  },

  onReady() {
    this.ctx = wx.createCameraContext();
  },

  onUnload() {
    this.stopRealtime();
  },

  onCameraReady() {
    this.setData({ cameraReady: true });
    console.log('摄像头就绪');
  },

  onCameraError(e) {
    console.error('摄像头错误:', e);
    wx.showToast({
      title: '摄像头打开失败',
      icon: 'none',
    });
  },

  // 拍照分析
  takePhoto() {
    if (this.data.analyzing || !this.ctx) return;

    this.ctx.takePhoto({
      quality: 'high',
      success: (res) => {
        this.analyzeImage(res.tempImagePath);
      },
      fail: (err) => {
        console.error('拍照失败:', err);
        wx.showToast({ title: '拍照失败', icon: 'none' });
      }
    });
  },

  // 从相册选择
  chooseFromAlbum() {
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sourceType: ['album'],
      success: (res) => {
        const tempPath = res.tempFiles[0].tempFilePath;
        this.analyzeImage(tempPath);
      }
    });
  },

  // 分析图片
  async analyzeImage(imagePath) {
    this.setData({ analyzing: true });

    wx.showLoading({ title: 'AI分析中...' });

    try {
      const result = await api.uploadFile('/analyze/image', imagePath);

      if (result.success) {
        const analysis = result.data.analysis;
        const dimensions = this.formatDimensions(analysis.scores);

        this.setData({
          result: result.data,
          dimensions,
        });

        wx.showToast({ title: '分析完成', icon: 'success' });
      } else {
        wx.showModal({
          title: '提示',
          content: result.message || '未检测到人体姿态',
          showCancel: false,
        });
      }
    } catch (err) {
      console.error('分析失败:', err);
      wx.showToast({ title: '分析失败，请重试', icon: 'none' });
    } finally {
      wx.hideLoading();
      this.setData({ analyzing: false });
    }
  },

  // 格式化维度分数
  formatDimensions(scores) {
    const names = {
      center_of_gravity: '重心控制',
      footwork: '脚法',
      handwork: '手法',
      body_position: '身体姿态',
      dynamic_movement: '动态动作',
      efficiency: '动作效率',
    };

    return Object.entries(scores).map(([key, score]) => ({
      key,
      name: names[key] || key,
      score: Math.round(score),
    }));
  },

  // 切换实时模式
  toggleMode() {
    if (this.data.isRealtime) {
      this.stopRealtime();
    } else {
      this.startRealtime();
    }
  },

  // 开始实时分析
  startRealtime() {
    this.setData({ isRealtime: true });
    this.realtimeLoop();
  },

  // 停止实时分析
  stopRealtime() {
    this.setData({ isRealtime: false });
    if (this.realtimeTimer) {
      clearTimeout(this.realtimeTimer);
      this.realtimeTimer = null;
    }
  },

  // 实时分析循环
  realtimeLoop() {
    if (!this.data.isRealtime || !this.ctx) return;

    this.ctx.takePhoto({
      quality: 'low',
      success: (res) => {
        this.realtimeAnalyze(res.tempImagePath);
      },
      complete: () => {
        // 每500ms分析一帧
        this.realtimeTimer = setTimeout(() => {
          this.realtimeLoop();
        }, 500);
      }
    });
  },

  // 实时分析单帧
  async realtimeAnalyze(imagePath) {
    try {
      const fs = wx.getFileSystemManager();
      const base64 = fs.readFileSync(imagePath, 'base64');

      const result = await api.post('/analyze/realtime', {
        base64: `data:image/jpeg;base64,${base64}`,
      });

      if (result.success && result.detected) {
        // 实时更新分数显示
        console.log('实时分数:', result.data.score);
      }
    } catch (err) {
      // 实时模式下静默处理错误
    }
  },

  // 保存结果
  saveResult() {
    if (!this.data.result) return;

    const record = {
      id: this.data.result.id,
      timestamp: new Date().toISOString(),
      score: this.data.result.analysis.total_score,
      scores: this.data.result.analysis.scores,
      problems: this.data.result.analysis.problems,
    };

    // 保存到本地存储
    let history = wx.getStorageSync('analysis_history') || [];
    history.unshift(record);
    wx.setStorageSync('analysis_history', history);

    wx.showToast({ title: '已保存', icon: 'success' });
  },

  // 重新分析
  retake() {
    this.setData({ result: null, dimensions: [] });
  },
});
