Page({
  data: {
    records: [],
  },

  onLoad() {
    this.loadRecords();
  },

  onShow() {
    this.loadRecords();
  },

  loadRecords() {
    const history = wx.getStorageSync('analysis_history') || [];

    const records = history.map(record => {
      const scores = record.scores || {};
      const score = Math.round(record.score || 0);
      const grade = this.getGrade(score);

      // 获取分数最高的维度
      const topDimensions = Object.entries(scores)
        .map(([key, val]) => ({
          name: this.getDimensionName(key),
          score: Math.round(val),
        }))
        .sort((a, b) => b.score - a.score)
        .slice(0, 3);

      return {
        id: record.id,
        score,
        grade,
        topDimensions,
        date: this.formatDate(record.timestamp),
        problemCount: record.problems ? record.problems.length : 0,
      };
    });

    this.setData({ records });
  },

  getGrade(score) {
    if (score >= 90) return 'S';
    if (score >= 80) return 'A';
    if (score >= 70) return 'B';
    if (score >= 60) return 'C';
    return 'D';
  },

  getDimensionName(key) {
    const names = {
      center_of_gravity: '重心',
      footwork: '脚法',
      handwork: '手法',
      body_position: '姿态',
      dynamic_movement: '动态',
      efficiency: '效率',
    };
    return names[key] || key;
  },

  formatDate(timestamp) {
    const date = new Date(timestamp);
    const month = date.getMonth() + 1;
    const day = date.getDate();
    const hour = date.getHours();
    const minute = date.getMinutes();
    return `${month}月${day}日 ${hour}:${minute < 10 ? '0' + minute : minute}`;
  },

  viewDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/analysis/analysis?id=${id}`,
    });
  },

  goToCamera() {
    wx.switchTab({ url: '/pages/camera/camera' });
  },
});
