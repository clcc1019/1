const api = require("../../utils/api");

Page({
  data: {
    loggedIn: false,
    products: [],
    balance: "0.00",
    productCount: 0,
    isAdmin: false,
    // Auth form
    mode: 'login',
    phone: '',
    password: '',
    inviteCode: '',
    loading: false
  },

  onShow() {
    this.loadData();
  },

  loadData() {
    const token = wx.getStorageSync("token");
    const loggedIn = !!token;

    if (loggedIn) {
      getApp().globalData.token = token;
    }

    // 商品始终加载，无需登录
    api.getProducts().then(data => {
      if (data.ok) {
        var products = (data.products || []).map(function(p) {
          p._img = api.imgUrl(p.image);
          return p;
        });
        this.setData({ products: products, productCount: products.length, loggedIn: loggedIn });
      }
    });

    // 只有登录后才加载用户数据
    if (loggedIn) {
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
    }
  },

  // === 登录/注册表单 ===
  onPhoneInput(e) { this.setData({ phone: e.detail.value }); },
  onPasswordInput(e) { this.setData({ password: e.detail.value }); },
  onInviteInput(e) { this.setData({ inviteCode: e.detail.value }); },

  switchMode() {
    this.setData({ mode: this.data.mode === 'login' ? 'register' : 'login' });
  },

  doLogin() {
    const { phone, password } = this.data;
    if (!phone || !password) {
      wx.showToast({ title: "请填写手机号和密码", icon: 'none' });
      return;
    }
    this.setData({ loading: true });
    api.login(phone, password).then(res => {
      this.setData({ loading: false });
      if (res.ok && res.user) {
        wx.setStorageSync('token', String(res.user.id));
        getApp().globalData.token = String(res.user.id);
        wx.showToast({ title: '登录成功', icon: 'success' });
        this.setData({ phone: '', password: '', inviteCode: '' });
        this.loadData();
      } else {
        wx.showToast({ title: res.msg || '登录失败', icon: 'none' });
      }
    }).catch(() => this.setData({ loading: false }));
  },

  doRegister() {
    const { phone, password, inviteCode } = this.data;
    if (!phone || !password) {
      wx.showToast({ title: "请填写手机号和密码", icon: 'none' });
      return;
    }
    this.setData({ loading: true });
    api.register(phone, password, inviteCode).then(res => {
      this.setData({ loading: false });
      if (res.ok && res.user) {
        wx.setStorageSync('token', String(res.user.id));
        getApp().globalData.token = String(res.user.id);
        wx.showToast({ title: '注册成功', icon: 'success' });
        this.setData({ phone: '', password: '', inviteCode: '' });
        this.loadData();
      } else {
        wx.showToast({ title: res.msg || '注册失败', icon: 'none' });
      }
    }).catch(() => this.setData({ loading: false }));
  },

  goProduct(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: "/pages/product/product?productId=" + id });
  },

  goAdmin() {
    const token = wx.getStorageSync("token");
    if (!token) {
      wx.showToast({ title: "请先登录", icon: "none" });
      return;
    }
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
