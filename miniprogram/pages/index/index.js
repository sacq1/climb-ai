Page({
  data: {
    recentRecords: [],
    knowledgeItems: [
      { id: 1, title: '攀岩基本手法', summary: '正手、反手、侧拉三种基本抓点方式详解' },
      { id: 2, title: '脚法入门', summary: '用脚尖精准踩点，减轻手臂负担' },
      { id: 3, title: '重心控制', summary: '降低重心，让腿承担更多体重' },
      { id: 4, title: '三点固定原则', summary: '移动时保持三点接触岩壁' },
    ],
  },

  onLoad() {
    this.loadRecentRecords();
  },

  onShow() {
    this.loadRecentRecords();
  },

  loadRecentRecords() {
    const history = wx.getStorageSync('analysis_history') || [];
    const recent = history.slice(0, 5).map(record => ({
      id: record.id,
      score: Math.round(record.score),
      date: this.formatDate(record.timestamp),
      problemCount: record.problems ? record.problems.length : 0,
    }));
    this.setData({ recentRecords: recent });
  },

  formatDate(timestamp) {
    const date = new Date(timestamp);
    const month = date.getMonth() + 1;
    const day = date.getDate();
    const hour = date.getHours();
    const minute = date.getMinutes();
    return `${month}月${day}日 ${hour}:${minute < 10 ? '0' + minute : minute}`;
  },

  goToCamera() {
    wx.switchTab({ url: '/pages/camera/camera' });
  },

  goToHistory() {
    wx.switchTab({ url: '/pages/history/history' });
  },

  goToKnowledge() {
    wx.showToast({ title: '即将上线', icon: 'none' });
  },

  viewRecord(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/analysis/analysis?id=${id}`,
    });
  },
});
