/**
 * PetPal 宠伴 - 成长记录（真实模式）
 */
Page({
  data: {
    petId: null, pet: null, growth: [], loading: true,
  },

  onLoad(options) {
    this.setData({ petId: options.pet_id });
    this.loadGrowth();
  },

  loadGrowth() {
    const app = getApp();
    app.request('/pets/' + this.data.petId + '/growth')
      .then((data) => this.setData({
        loading: false, pet: data.pet, growth: data.growth || []
      }))
      .catch(() => this.setData({ loading: false }));
  }
});
