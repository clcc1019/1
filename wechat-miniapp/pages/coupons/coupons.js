const api = require("../../utils/api");
Page({
  data: { myCoupons: [], availableCoupons: [] },
  onShow() {
    const token = wx.getStorageSync("token");
    if (!token) return wx.switchTab({ url: "/pages/home/home" });
    getApp().globalData.token = token;
    api.getMyCoupons().then(d => { if (d.ok) this.setData({ myCoupons: d.coupons || [] }); });
    api.getAvailableCoupons().then(d => { if (d.ok) this.setData({ availableCoupons: d.coupons || [] }); });
  },
  claimCoupon(e) {
    const code = e.currentTarget.dataset.code;
    api.claimCoupon(code).then(d => {
      wx.showToast({ title: d.msg || (d.ok ? "棰嗗彇鎴愬姛" : "棰嗗彇澶辫触"), icon: d.ok ? "success" : "none" });
      if (d.ok) {
        api.getMyCoupons().then(d2 => { if (d2.ok) this.setData({ myCoupons: d2.coupons || [] }); });
        api.getAvailableCoupons().then(d2 => { if (d2.ok) this.setData({ availableCoupons: d2.coupons || [] }); });
      }
    });
  }
});


