/**
 * PetPal 宠伴 - 鉴定报告页（真实模式）
 */
Page({
  data: {
    reportId: null,
    imageUrl: '',
    loading: true,
    report: null,
    showPoem: false,
    poem: '',
    poemLoading: false,
  },

  onLoad(options) {
    this.setData({
      reportId: options.report_id,
      imageUrl: decodeURIComponent(options.image_url || ''),
    });

    const isMock = options.mock === '1';
    if (isMock) {
      // 演示模式 - 读本地缓存
      const lastReport = wx.getStorageSync('last_report');
      if (lastReport) {
        this.setData({
          loading: false,
          report: lastReport.result || lastReport,
        });
      } else {
        this.setData({ loading: false });
      }
    } else {
      // 真实模式 - 请求后端
      this.loadReport();
    }
  },

  loadReport() {
    const app = getApp();
    app.request('/analysis/report/' + this.data.reportId)
      .then((data) => {
        this.setData({ loading: false, report: data.result });
      })
      .catch(() => {
        this.setData({ loading: false });
        wx.showToast({ title: '加载失败', icon: 'none' });
      });
  },

  generateTagCard() {
    const report = this.data.report;
    if (!report) return;
    const tags = (report.tags || []).join(' · ');
    const breed = report.analysis?.breed?.name || '宠物';
    wx.setClipboardData({
      data: `我家${breed}的性格标签：\n${tags}\n——来自 PetPal AI 鉴定`,
    });
    wx.showToast({ title: '已复制！', icon: 'success' });
  },

  generatePoem() {
    this.setData({ poemLoading: true });
    const breed = this.data.report?.analysis?.breed?.name || '宝贝';
    const poems = [
      `《午后的${breed.slice(0, 1)}》\n你蜷成一团阳光\n呼噜声丈量着时间\n尾巴尖轻轻抖动\n是在梦里追蝴蝶吗`,
      `《${breed}的哲学》\n你总是那么从容\n把一天睡成两半\n一半在梦里\n一半在我的心上`,
    ];
    setTimeout(() => {
      this.setData({
        poemLoading: false,
        poem: poems[Math.floor(Math.random() * poems.length)],
        showPoem: true,
      });
    }, 600);
  },

  closePoem() { this.setData({ showPoem: false }); },
  saveToPet() { wx.showToast({ title: '已保存 ✅', icon: 'success' }); },
  onShareAppMessage() {
    return { title: '来看看我家主子的鉴定报告！', path: '/pages/index/index' };
  }
});
