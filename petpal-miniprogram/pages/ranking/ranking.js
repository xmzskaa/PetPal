/**
 * PetPal 宠伴 - 排行榜（真实模式）
 */
Page({
  data: {
    categories: [
      { key: 'cute', name: '最萌颜值', icon: '👑' },
      { key: 'funny', name: '最佳表情包', icon: '😂' },
      { key: 'popular', name: '人气之星', icon: '⭐' },
    ],
    currentCategory: 'cute',
    rankings: [],
    loading: true,
    myVotes: 5,
  },

  onLoad() { this.loadRankings(); },
  onShow() { this.loadRankings(); },

  loadRankings() {
    this.setData({ loading: true });
    const app = getApp();
    app.request('/rankings/list', { category: this.data.currentCategory })
      .then((data) => this.setData({ loading: false, rankings: data.rankings || [] }))
      .catch(() => this.setData({ loading: false }));
  },

  switchCategory(e) {
    this.setData({ currentCategory: e.currentTarget.dataset.key });
    this.loadRankings();
  },

  vote(e) {
    const petId = e.currentTarget.dataset.petid;
    const userInfo = wx.getStorageSync('userInfo');
    if (!userInfo) {
      wx.showToast({ title: '请先登录', icon: 'none' });
      return;
    }
    const app = getApp();
    app.request('/rankings/vote', {
      user_id: userInfo.id, pet_id: petId, category: this.data.currentCategory
    }, 'POST').then(() => {
      this.setData({ myVotes: this.data.myVotes - 1 });
      wx.showToast({ title: '投票成功 ✅', icon: 'success' });
      this.loadRankings();
    }).catch((err) => {
      wx.showToast({ title: err.msg || '投票失败', icon: 'none' });
    });
  },

  joinRanking() {
    wx.switchTab({ url: '/pages/pet/pet' });
  }
});
