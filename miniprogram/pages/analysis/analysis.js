Page({
  data: {
    record: {},
    dimensions: [],
  },

  onLoad(options) {
    const { id } = options;
    this.loadRecord(id);
  },

  loadRecord(id) {
    const history = wx.getStorageSync('analysis_history') || [];
    const record = history.find(r => r.id === id);

    if (!record) {
      wx.showToast({ title: '记录不存在', icon: 'none' });
      setTimeout(() => wx.navigateBack(), 1500);
      return;
    }

    const score = Math.round(record.score || 0);
    const grade = this.getGrade(score);

    const dimensionNames = {
      center_of_gravity: '重心控制',
      footwork: '脚法',
      handwork: '手法',
      body_position: '身体姿态',
      dynamic_movement: '动态动作',
      efficiency: '动作效率',
    };

    const dimensions = Object.entries(record.scores || {}).map(([key, val]) => ({
      name: dimensionNames[key] || key,
      score: Math.round(val),
    }));

    const problems = (record.problems || []).map(p => ({
      ...p,
      name: p.name || p.type,
      suggestion: p.suggestion || '',
    }));

    this.setData({
      record: { ...record, score, grade, problems },
      dimensions,
    });
  },

  getGrade(score) {
    if (score >= 90) return 'S';
    if (score >= 80) return 'A';
    if (score >= 70) return 'B';
    if (score >= 60) return 'C';
    return 'D';
  },

  deleteRecord() {
    wx.showModal({
      title: '确认删除',
      content: '确定删除这条分析记录吗？',
      success: (res) => {
        if (res.confirm) {
          const history = wx.getStorageSync('analysis_history') || [];
          const newHistory = history.filter(r => r.id !== this.data.record.id);
          wx.setStorageSync('analysis_history', newHistory);
          wx.showToast({ title: '已删除', icon: 'success' });
          setTimeout(() => wx.navigateBack(), 1500);
        }
      }
    });
  },
});
