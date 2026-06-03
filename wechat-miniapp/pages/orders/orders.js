const api = require("../../utils/api");
Page({
  data: { orders: [], productsMap: {} },
  onShow() {
    const token = wx.getStorageSync("token");
    if (!token) return wx.switchTab({ url: "/pages/home/home" });
    getApp().globalData.token = token;

    api.getProducts().then(data => {
      if (data.ok && data.products) {
        const map = {};
        data.products.forEach(p => { map[p.id] = p.name; });
        this.setData({ productsMap: map });
      }
    });

    api.getOrders().then(data => {
      if (data.ok) this.setData({ orders: data.orders || [] });
    });
  }
});

