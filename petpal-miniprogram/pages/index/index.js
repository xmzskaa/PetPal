/**
 * PetPal 宠伴 - 首页（真实模式，对接后端）
 */
Page({
  data: {
    user: null,
    analyzing: false,
  },

  onShow() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo) this.setData({ user: userInfo });
  },

  onTakePhoto() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo) {
      this.setData({ user: userInfo });
      this.chooseSource();
      return;
    }

    // 未登录 → 主动登录
    wx.showLoading({ title: '登录中...' });
    const app = getApp();
    wx.request({
      url: app.globalData.baseUrl + '/auth/login',
      method: 'POST',
      data: { device_id: app.globalData.deviceId },
      success: (res) => {
        wx.hideLoading();
        if (res.data && res.data.code === 0) {
          wx.setStorageSync('userInfo', res.data.data);
          app.globalData.userInfo = res.data.data;
          this.setData({ user: res.data.data });
          this.chooseSource();
        } else {
          wx.showToast({ title: '登录失败', icon: 'none' });
        }
      },
      fail: () => {
        wx.hideLoading();
        wx.showModal({
          title: '连接失败',
          content: '请确认后端已启动（终端运行 python run.py）',
          showCancel: false,
        });
      }
    });
  },

  chooseSource() {
    wx.showActionSheet({
      itemList: ['拍照', '从相册选择'],
      success: (res) => {
        if (res.tapIndex === 0) this.takePhoto();
        else this.chooseImage();
      }
    });
  },

  takePhoto() {
    wx.chooseMedia({
      count: 1, mediaType: ['image'], sourceType: ['camera'],
      success: (res) => this.uploadAndAnalyze(res.tempFiles[0].tempFilePath)
    });
  },

  chooseImage() {
    wx.chooseMedia({
      count: 1, mediaType: ['image'], sourceType: ['album'],
      success: (res) => this.uploadAndAnalyze(res.tempFiles[0].tempFilePath)
    });
  },

  uploadAndAnalyze(filePath) {
    this.setData({ analyzing: true });
    const app = getApp();
    const user = wx.getStorageSync('userInfo');

    wx.uploadFile({
      url: app.globalData.baseUrl + '/analysis/upload',
      filePath,
      name: 'image',
      formData: { user_id: user ? user.id : 1 },
      success: (res) => {
        const data = JSON.parse(res.data);
        if (data.code === 0) {
          // 把结果存到本地，报告页共用
          wx.setStorageSync('last_report', data.data);
          wx.navigateTo({
            url: `/pages/report/report?report_id=${data.data.report_id}&image_url=${encodeURIComponent(data.data.image_url)}&mock=0`
          });
        } else {
          wx.showToast({ title: data.msg || '分析失败', icon: 'none' });
        }
      },
      fail: () => {
        wx.showToast({ title: '网络错误', icon: 'none' });
      },
      complete: () => {
        this.setData({ analyzing: false });
      }
    });
  }
});
