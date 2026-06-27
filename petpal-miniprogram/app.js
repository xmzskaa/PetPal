/**
 * PetPal 宠伴 - 小程序入口
 */
App({
  globalData: {
    userInfo: null,
    deviceId: '',
    baseUrl: 'http://10.63.69.208:5000/api',  // 开发环境地址，上线后更换
    loginReady: false,
    loginCallbacks: [],
  },

  onLaunch() {
    // 生成设备ID（简化登录用）
    const deviceId = wx.getStorageSync('device_id');
    if (deviceId) {
      this.globalData.deviceId = deviceId;
    } else {
      const newId = 'petpal_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
      wx.setStorageSync('device_id', newId);
      this.globalData.deviceId = newId;
    }

    // 自动登录
    this.autoLogin();
  },

  autoLogin() {
    const deviceId = this.globalData.deviceId;
    if (!deviceId) {
      this.globalData.loginReady = true;
      return;
    }

    wx.request({
      url: this.globalData.baseUrl + '/auth/login',
      method: 'POST',
      data: { device_id: deviceId },
      success: (res) => {
        if (res.data && res.data.code === 0) {
          this.globalData.userInfo = res.data.data;
          wx.setStorageSync('userInfo', res.data.data);
          console.log('[PetPal] 登录成功', res.data.data);
        } else {
          console.error('[PetPal] 登录失败', res.data);
        }
      },
      fail: (err) => {
        console.error('[PetPal] 网络请求失败', err);
      },
      complete: () => {
        this.globalData.loginReady = true;
        this.globalData.loginCallbacks.forEach(cb => cb());
        this.globalData.loginCallbacks = [];
      }
    });
  },

  // 等待登录完成
  waitLogin(callback) {
    if (this.globalData.loginReady) {
      callback();
    } else {
      this.globalData.loginCallbacks.push(callback);
    }
  },

  // 封装请求方法
  request(url, data = {}, method = 'GET') {
    return new Promise((resolve, reject) => {
      wx.request({
        url: this.globalData.baseUrl + url,
        method,
        data,
        header: { 'Content-Type': 'application/json' },
        success: (res) => {
          if (res.data.code === 0) {
            resolve(res.data.data);
          } else {
            reject(res.data);
          }
        },
        fail: reject
      });
    });
  },

  // 上传图片
  uploadFile(url, filePath, formData = {}) {
    return new Promise((resolve, reject) => {
      wx.uploadFile({
        url: this.globalData.baseUrl + url,
        filePath,
        name: 'image',
        formData,
        success: (res) => {
          const data = JSON.parse(res.data);
          if (data.code === 0) {
            resolve(data.data);
          } else {
            reject(data);
          }
        },
        fail: reject
      });
    });
  }
});
