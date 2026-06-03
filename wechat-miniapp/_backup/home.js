const api = require("../../utils/api");

Page({
  data: {
    balance: "0.00",
    chainPosition: "-",
    productCount: 0,
    inviteCount: 0,
    products: [],
    isAdmin: false
  },

  onShow() {
    this.loadData();
  },

  loadData() {
    const token = wx.getStorageSync("token");
    if (!token) {
      wx.reLaunch({ url: "/pages/index/index" });
      return;
    }
    getApp().globalData.token = token;
    getApp().globalData.isAdmin = this.data.isAdmin;

    api.getProducts().then(data => {
      if (data.ok) {
        var products = (data.products || []).map(function(p) {
          p._img = api.imgUrl(p.image);
          return p;
        });
        this.setData({ products: products, productCount: products.length });
      }
    });

    api.getMe().then(data => {
      if (data.ok) {
        getApp().globalData.userInfo = data.user;
        getApp().globalData.isAdmin = data.user.is_admin === 1;
        this.setData({
          balance: (data.user.balance || 0).toFixed(2),
          isAdmin: data.user.is_admin === 1
        });
      }
    });

    api.getChainInfo().then(data => {
      if (data.ok && data.my_position) {
        this.setData({ chainPosition: "#" + data.my_position.position });
      }
    });

    api.getInvitees().then(data => {
      if (data.ok) {
        this.setData({ inviteCount: data.invitees ? data.invitees.length : 0 });
      }
    });
  },

  goProduct(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: "/pages/product/product?productId=" + id });
  },

  goAdmin() {
    const isAdmin = getApp().globalData.isAdmin;
    if (!isAdmin) {
      wx.showToast({ title: "需要管理员权限", icon: "none" });
      return;
    }
    wx.navigateTo({ url: "/pages/admin/admin" });
  },

  imgError: function(e) {
    var idx = e.currentTarget.dataset.idx;
    if (idx === undefined) return;
    var key = "products[" + idx + "]._img";
    this.setData({ [key]: "/images/home.png" })
  }
});