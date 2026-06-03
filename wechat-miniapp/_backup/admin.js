const api = require("../../utils/api");
Page({
  data: {
    tab: "users",
    users: [], products: [], orders: [], settings: [],
    newPhone: "", pName: "", pPrice: "", pStock: "", pDesc: ""
  },
  onShow() {
    const token = wx.getStorageSync("token");
    if (!token) return wx.reLaunch({ url: "/pages/index/index" });
    getApp().globalData.token = token;
    this.loadUsers(); this.loadProducts(); this.loadOrders(); this.loadSettings();
  },
  switchTab(e) { this.setData({ tab: e.currentTarget.dataset.tab }); },
  onPhoneInput(e) { this.setData({ newPhone: e.detail.value }); },
  onPName(e) { this.setData({ pName: e.detail.value }); },
  onPPrice(e) { this.setData({ pPrice: e.detail.value }); },
  onPStock(e) { this.setData({ pStock: e.detail.value }); },
  onPDesc(e) { this.setData({ pDesc: e.detail.value }); },
  onSettingChange(e) {
    const key = e.currentTarget.dataset.key;
    const val = e.detail.value;
    const s = [...this.data.settings];
    const idx = s.findIndex(x => x.key === key);
    if (idx >= 0) { s[idx].value = val; this.setData({ settings: s }); }
  },
  loadUsers() { api.getAdminUsers().then(d => { if (d.ok) { let users = (d.users||[]).map(u => ({...u, balance_display: (u.balance||0).toFixed(2)})); this.setData({ users }); } }); },
  loadProducts() { api.getAdminProducts().then(d => { if (d.ok) this.setData({ products: d.products || [] }); }); },
  loadOrders() { api.getAdminOrders().then(d => { if (d.ok) this.setData({ orders: d.orders || [] }); }); },
  loadSettings() { api.getAdminSettings().then(d => { if (d.ok) this.setData({ settings: d.settings || [] }); }); },
  addUser() {
    if (!this.data.newPhone) return;
    api.createAdminUser({ phone: this.data.newPhone, password: "123456" }).then(d => {
      wx.showToast({ title: d.msg || (d.ok ? "添加成功" : "失败"), icon: d.ok ? "success" : "none" });
      if (d.ok) { this.setData({ newPhone: "" }); this.loadUsers(); }
    });
  },
  addBalance(e) {
    const id = e.currentTarget.dataset.id;
    wx.showPrompt ? wx.showPrompt({ title: "输入金额", success: (r) => {
      if (r.value) api.updateUserBalance(id, parseFloat(r.value)).then(d => {
        wx.showToast({ title: d.msg || (d.ok ? "成功" : "失败"), icon: d.ok ? "success" : "none" });
        if (d.ok) this.loadUsers();
      });
    }}) : wx.showModal({ title: "输入金额", content: "暂不支持此功能", showCancel: false });
  },
  resetPwd(e) {
    const id = e.currentTarget.dataset.id;
    api.updateUserPassword(id, "123456").then(d => {
      wx.showToast({ title: d.msg || (d.ok ? "重置为123456" : "失败"), icon: d.ok ? "success" : "none" });
    });
  },
  addProduct() {
    const { pName, pPrice, pStock, pDesc } = this.data;
    if (!pName || !pPrice) return wx.showToast({ title: "名称和价格必填", icon: "none" });
    api.createProduct({ name: pName, price: parseFloat(pPrice), stock: parseInt(pStock) || 0, description: pDesc || "" }).then(d => {
      wx.showToast({ title: d.msg || (d.ok ? "添加成功" : "失败"), icon: d.ok ? "success" : "none" });
      if (d.ok) { this.setData({ pName: "", pPrice: "", pStock: "", pDesc: "" }); this.loadProducts(); }
    });
  },
  deleteProduct(e) {
    const id = e.currentTarget.dataset.id;
    wx.showModal({ title: "确认删除？", success: (r) => {
      if (r.confirm) api.deleteProduct(id).then(d => {
        wx.showToast({ title: d.msg || (d.ok ? "已删除" : "失败"), icon: d.ok ? "success" : "none" });
        if (d.ok) this.loadProducts();
      });
    }});
  },
  saveSettings() {
    const s = {};
    this.data.settings.forEach(x => s[x.key] = x.value);
    api.updateAdminSettings(s).then(d => {
      wx.showToast({ title: d.msg || (d.ok ? "保存成功" : "失败"), icon: d.ok ? "success" : "none" });
    });
  }
});
