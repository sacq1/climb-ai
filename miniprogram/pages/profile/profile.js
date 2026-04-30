Page({
  data: {
    userInfo: {},
    stats: {
      totalAnalyses: 0,
      bestScore: 0,
      avgScore: 0,
    },
  },

  onLoad() {
    this.loadUserInfo();
    this.loadStats();
  },

  onShow() {
    this.loadStats();
  },

  loadUserInfo() {
    const userInfo = wx.getStorageSync('user_info') || {};
    this.setData({ userInfo });
  },

  loadStats() {
    const history = wx.getStorageSync('analysis_history') || [];

    const totalAnalyses = history.length;
    const scores = history.map(r => r.score || 0);
    const bestScore = scores.length > 0 ? Math.round(Math.max(...scores)) : 0;
    const avgScore = scores.length > 0
      ? Math.round(scores.reduce((a, b) => a + b, 0) / scores.length)
      : 0;

    this.setData({
      stats: { totalAnalyses, bestScore, avgScore },
    });
  },

  editProfile() {
    wx.showToast({ title: '即将上线', icon: 'none' });
  },

  setLevel() {
    wx.showActionSheet({
      itemList: ['初学者', 'V0-V2', 'V3-V4', 'V5-V6', 'V7+'],
      success: (res) => {
        const levels = ['初学者', 'V0-V2', 'V3-V4', 'V5-V6', 'V7+'];
        const level = levels[res.tapIndex];
        const userInfo = this.data.userInfo;
        userInfo.level = level;
        wx.setStorageSync('user_info', userInfo);
        this.setData({ userInfo });
        wx.showToast({ title: '已更新', icon: 'success' });
      }
    });
  },

  clearHistory() {
    wx.showModal({
      title: '确认清除',
      content: '将删除所有分析记录，此操作不可恢复',
      success: (res) => {
        if (res.confirm) {
          wx.removeStorageSync('analysis_history');
          this.loadStats();
          wx.showToast({ title: '已清除', icon: 'success' });
        }
      }
    });
  },

  about() {
    wx.showModal({
      title: '关于 ClimbAI',
      content: 'ClimbAI 是一款基于AI姿态估计技术的攀岩技术分析工具。通过摄像头拍摄攀岩动作，自动分析技术并给出改进建议。\n\n版本：v1.0.0\n岩行中国，用科技助力每一次攀登',
      showCancel: false,
    });
  },
});
