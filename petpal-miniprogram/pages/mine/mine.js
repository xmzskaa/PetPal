/**
 * PetPal 宠伴 - 个人中心（真实模式）
 */
Page({
  data: {
    user: null,
    reports: [],
    loading: true,
    stats: { total: 0, pets: 0, days: 0 }
  },

  onShow() {
    const userInfo = wx.getStorageSync('userInfo');
    this.setData({ user: userInfo });
    if (userInfo) {
      this.loadData(userInfo);
    } else {
      this.setData({ loading: false });
    }
  },

  loadData(userInfo) {
    const app = getApp();
    app.request('/analysis/history', { user_id: userInfo.id, per_page: 5 })
      .then((data) => {
        this.setData({ reports: data.reports || [], 'stats.total': data.total || 0, loading: false });
      })
      .catch(() => this.setData({ loading: false }));
    app.request('/pets/list', { user_id: userInfo.id })
      .then((data) => this.setData({ 'stats.pets': (data || []).length }));
  },

  viewReport(e) {
    const id = e.currentTarget.dataset.id;
    const image = e.currentTarget.dataset.image || '';
    wx.navigateTo({ url: `/pages/report/report?report_id=${id}&image_url=${encodeURIComponent(image)}&mock=0` });
  },

  showAbout() {
    wx.showModal({
      title: '关于 PetPal',
      content: 'PetPal v1.0\nAI 智能宠物鉴定助手\n操作系统大作业项目',
      showCancel: false,
    });
  }
});
