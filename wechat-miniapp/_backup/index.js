const api = require('../../utils/api');

Page({
  data: {
    mode: 'login',
    phone: '',
    password: '',
    inviteCode: '',
    loading: false
  },

  onPhoneInput(e) { this.setData({ phone: e.detail.value }); },
  onPasswordInput(e) { this.setData({ password: e.detail.value }); },
  onInviteInput(e) { this.setData({ inviteCode: e.detail.value }); },

  switchMode() {
    this.setData({ mode: this.data.mode === 'login' ? 'register' : 'login' });
  },

  doLogin() {
    const { phone, password } = this.data;
    if (!phone || !password) {
      wx.showToast({ title: '请填写手机号和密码', icon: 'none' });
      return;
    }
    this.setData({ loading: true });
    api.login(phone, password).then(res => {
      this.setData({ loading: false });
      if (res.ok && res.user) {
        wx.setStorageSync('token', String(res.user.id));
        getApp().globalData.token = String(res.user.id);
        wx.showToast({ title: '登录成功', icon: 'success' });
        wx.reLaunch({ url: '/pages/home/home' });
      } else {
        wx.showToast({ title: res.msg || '登录失败', icon: 'none' });
      }
    }).catch(() => {
      this.setData({ loading: false });
    });
  },

  doRegister() {
    const { phone, password, inviteCode } = this.data;
    if (!phone || !password) {
      wx.showToast({ title: '请填写手机号和密码', icon: 'none' });
      return;
    }
    this.setData({ loading: true });
    api.register(phone, password, inviteCode).then(res => {
      this.setData({ loading: false });
      if (res.ok && res.user) {
        wx.setStorageSync('token', String(res.user.id));
        getApp().globalData.token = String(res.user.id);
        wx.showToast({ title: '注册成功', icon: 'success' });
        wx.reLaunch({ url: '/pages/home/home' });
      } else {
        wx.showToast({ title: res.msg || '注册失败', icon: 'none' });
      }
    }).catch(() => {
      this.setData({ loading: false });
    });
  },

  onWxLogin() {
    wx.login({
      success: res => {
        if (res.code) {
          api.wxLogin(res.code, '').then(data => {
            if (data.ok && data.user) {
              wx.setStorageSync('token', String(data.user.id));
              getApp().globalData.token = String(data.user.id);
              wx.reLaunch({ url: '/pages/home/home' });
            } else {
              wx.showToast({ title: data.msg || '微信登录失败', icon: 'none' });
            }
          });
        }
      }
    });
  }
});
