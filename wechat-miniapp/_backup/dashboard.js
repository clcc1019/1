const api = require("../../utils/api");

Page({
  data: {
    avatar: "👤",
    nickname: "游客",
    phone: "",
    inviteCode: "",
    chainInfo: {},
    rebates: [],
    invitees: [],
    isAdmin: false
  },

  onShow() {
    this.loadData();
  },

  loadData() {
    const token = wx.getStorageSync("token");
    if (!token) return wx.reLaunch({ url: "/pages/index/index" });
    getApp().globalData.token = token;

    api.getMe().then(data => {
      if (data.ok) {
        const u = data.user;
        this.setData({
          nickname: u.nickname || "未设置昵称",
          phone: u.phone || "",
          inviteCode: u.invitation_code || "",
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

  goAdmin() {
    if (!this.data.isAdmin) {
      wx.showToast({ title: "需要管理员权限", icon: "none" });
      return;
    }
    wx.navigateTo({ url: "/pages/admin/admin" });
  },

  copyInvite() {
    wx.setClipboardData({ data: this.data.inviteCode });
    wx.showToast({ title: "复制成功", icon: "success" });
  },

  onLogout() {
    wx.showModal({
      title: "确认登出",
      content: "确定要登出吗？",
      success: (res) => {
        if (res.confirm) {
          wx.removeStorageSync("token");
          getApp().globalData.token = null;
          getApp().globalData.userInfo = null;
          wx.reLaunch({ url: "/pages/index/index" });
        }
      }
    });
  }
});