/**
 * PetPal 宠伴 - 宠物档案（真实模式）
 */
Page({
  data: {
    pets: [],
    loading: true,
  },

  onShow() {
    this.loadPets();
  },

  loadPets() {
    const userInfo = wx.getStorageSync('userInfo');
    if (!userInfo) {
      this.setData({ loading: false });
      return;
    }
    const app = getApp();
    app.request('/pets/list', { user_id: userInfo.id })
      .then((data) => this.setData({ pets: data || [], loading: false }))
      .catch(() => this.setData({ loading: false }));
  },

  selectPet(e) {
    const petId = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/pet/growth/growth?pet_id=${petId}` });
  },

  createPet() {
    wx.showModal({
      title: '新建宠物档案',
      editable: true,
      placeholderText: '输入宠物名字',
      success: (res) => {
        if (res.confirm && res.content) {
          const userInfo = wx.getStorageSync('userInfo');
          const app = getApp();
          app.request('/pets/create', {
            user_id: userInfo.id, name: res.content
          }, 'POST').then(() => {
            wx.showToast({ title: '创建成功', icon: 'success' });
            this.loadPets();
          });
        }
      }
    });
  }
});
