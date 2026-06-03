const api = require("../../utils/api");

Page({
  data: {
    product: null,
    loading: true,
    buying: false,
    loggedIn: false
  },

  onLoad(options) {
    const token = wx.getStorageSync("token");
    this.setData({ loggedIn: !!token });
    if (token) getApp().globalData.token = token;

    if (options.productId) {
      this.setData({ loading: true });
      api.getProducts().then(data => {
        if (data.ok && data.products) {
          var product = data.products.find(function(p) { return String(p.id) === options.productId; });
          if (product) {
            product._img = api.imgUrl(product.image);
          }
          this.setData({ product: product || null, loading: false });
          if (!product) {
            wx.showToast({ title: "商品不存在", icon: "none" });
          }
        } else {
          this.setData({ loading: false });
          wx.showToast({ title: "加载失败", icon: "none" });
        }
      }).catch(function() {
        this.setData({ loading: false });
      });
    } else {
      this.setData({ loading: false });
      wx.showToast({ title: "参数错误", icon: "none" });
    }
  },

  goBack() {
    wx.switchTab({ url: "/pages/home/home" });
  },

  goLogin() {
    wx.switchTab({ url: "/pages/home/home" });
  },

  buyProduct() {
    // 未登录则跳转登录
    if (!this.data.loggedIn) {
      wx.showToast({ title: "请先登录后再购买", icon: "none" });
      wx.switchTab({ url: "/pages/home/home" });
      return;
    }

    var product = this.data.product;
    if (!product) return;
    this.setData({ buying: true });

    api.createOrder({
      product_id: product.id,
      amount: product.price
    }).then(data => {
      this.setData({ buying: false });
      if (data.ok) {
        wx.showToast({ title: "购买成功", icon: "success" });
        setTimeout(function() {
          wx.switchTab({ url: "/pages/orders/orders" });
        }, 1500);
      } else {
        wx.showToast({ title: data.msg || "购买失败", icon: "none" });
      }
    }).catch(function() {
      this.setData({ buying: false });
    });
  },

  imgError: function(e) {
    var p = this.data.product;
    if (p) {
      p._img = "/images/home.png";
      this.setData({ product: p });
    }
  }
});


