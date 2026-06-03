const api = require("../../utils/api");

Page({
  data: {
    loggedIn: false,
    mode: 'login',
    phone: '',
    password: '',
    inviteCode: '',
    loading: false,
    avatar: "😁",
    nickname: "游客",
    phoneDisplay: "",
    inviteCodeDisplay: "",
    chainInfo: {},
    rebates: [],
    invitees: [],
    isAdmin: false
  },

  onShow() {
    this.checkLogin();
  },

  checkLogin() {
    const token = wx.getStorageSync("token");
    const loggedIn = !!token;
    this.setData({ loggedIn: loggedIn });
    if (loggedIn) {
      getApp().globalData.token = token;
      this.loadProfileData();
    }
  },

  loadProfileData() {
    api.getMe().then(data => {
      if (data.ok) {
        const u = data.user;
        this.setData({
          nickname: u.nickname || "未设置昵称",
          phoneDisplay: u.phone || "",
          inviteCodeDisplay: u.invitation_code || "",
          isAdmin: u.is_admin === 1
        });
        getApp().globalData.isAdmin = u.is_admin === 1;
      }
    });
    api.getChainInfo().then(data => {
      if (data.ok) this.setData({ chainInfo: data });
    });
    api.getRebates().then(data => {
      if (data.ok) this.setData({ rebates: data.rebates || [] });
    });
    api.getInvitees().then(data => {
      if (data.ok) this.setData({ invitees: data.invitees || [] });
    });
  },

  // Auth form handlers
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
        this.checkLogin();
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
        this.checkLogin();
      } else {
        wx.showToast({ title: res.msg || '注册失败', icon: 'none' });
      }
    }).catch(() => this.setData({ loading: false }));
  },

  goAdmin() {
    if (!this.data.isAdmin) {
      wx.showToast({ title: "需要管理员权限", icon: "none" });
      return;
    }
    wx.navigateTo({ url: "/pages/admin/admin" });
  },

  copyInvite() {
    wx.setClipboardData({ data: this.data.inviteCodeDisplay });
    wx.showToast({ title: "复制成功", icon: "success" });
  },

  onLogout() {
    wx.showModal({
      title: "确认退出",
      content: "确定要退出吗？",
      success: (res) => {
        if (res.confirm) {
          wx.removeStorageSync("token");
          getApp().globalData.token = null;
          getApp().globalData.userInfo = null;
          this.setData({ loggedIn: false, mode: 'login', phone: '', password: '' });
        }
      }
    });
  }
});
