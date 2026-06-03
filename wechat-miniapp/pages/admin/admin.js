const api = require('../../utils/api');

Page({
  data: {
    tab: 'users',
    users: [],
    products: [],
    orders: [],
    newPhone: '',
    newPwd: '',
    pName: '',
    pPrice: '',
    pStock: '',
    pImage: '',
    api: api
  },

  onShow() {
    this.loadUsers();
    this.loadProducts();
    this.loadOrders();
  },

  switchTab(e) {
    this.setData({ tab: e.currentTarget.dataset.tab });
  },

  onPhoneInput(e) {
    this.setData({ newPhone: e.detail.value });
  },

  onPwdInput(e) {
    this.setData({ newPwd: e.detail.value });
  },

  onPNameInput(e) {
    this.setData({ pName: e.detail.value });
  },

  onPPriceInput(e) {
    this.setData({ pPrice: e.detail.value });
  },

  onPStockInput(e) {
    this.setData({ pStock: e.detail.value });
  },

  loadUsers() {
    api.getAdminUsers().then(res => {
      if (res.ok) {
        const users = (res.users || []).map(u => ({
          ...u,
          balance_display: (u.balance || 0).toFixed(2)
        }));
        this.setData({ users });
      }
    });
  },

  loadProducts() {
    api.getAdminProducts().then(res => {
      if (res.ok) {
        this.setData({ products: res.products || [] });
      }
    });
  },

  loadOrders() {
    api.getAdminOrders().then(res => {
      if (res.ok) {
        this.setData({ orders: res.orders || [] });
      }
    });
  },

  addUser() {
    const { newPhone, newPwd } = this.data;
    if (!newPhone || !newPwd) {
      wx.showToast({ title: '请填写完整', icon: 'none' });
      return;
    }
    api.createAdminUser({ phone: newPhone, password: newPwd }).then(res => {
      wx.showToast({ title: res.msg || (res.ok ? '成功' : '失败'), icon: res.ok ? 'success' : 'none' });
      if (res.ok) {
        this.setData({ newPhone: '', newPwd: '' });
        this.loadUsers();
      }
    });
  },

  deleteUser(e) {
    const id = e.currentTarget.dataset.id;
    wx.showModal({
      title: '确认删除',
      content: '确定要删除该用户吗？',
      success: (res) => {
        if (res.confirm) {
          api.deleteUser(id).then(r => {
            wx.showToast({ title: r.msg || (r.ok ? '已删除' : '失败'), icon: r.ok ? 'success' : 'none' });
            if (r.ok) this.loadUsers();
          });
        }
      }
    });
  },

  addBalance(e) {
    const id = e.currentTarget.dataset.id;
    wx.showPrompt ? wx.showPrompt({ title: '输入金额', success: (r) => {
      if (r.value) {
        api.updateUserBalance(id, parseFloat(r.value)).then(res => {
          wx.showToast({ title: res.msg || (res.ok ? '成功' : '失败'), icon: res.ok ? 'success' : 'none' });
          if (res.ok) this.loadUsers();
        });
      }
    } }) : wx.showModal({ title: '提示', content: '请使用最新版开发者工具', showCancel: false });
  },

  resetPwd(e) {
    const id = e.currentTarget.dataset.id;
    api.updateUserPassword(id, '123456').then(res => {
      wx.showToast({ title: res.msg || (res.ok ? '密码已重置为 123456' : '失败'), icon: res.ok ? 'success' : 'none' });
    });
  },

  chooseImage() {
    wx.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const tempFilePath = res.tempFilePaths[0];
        wx.uploadFile({
          url: api.SERVER_URL + '/api/upload',
          filePath: tempFilePath,
          name: 'file',
          success: (uploadRes) => {
            try {
              const data = JSON.parse(uploadRes.data);
              if (data.ok) {
                this.setData({ pImage: api.SERVER_URL + data.url });
              }
            } catch (e) {
              wx.showToast({ title: '上传失败', icon: 'none' });
            }
          }
        });
      }
    });
  },

  addProduct() {
    const { pName, pPrice, pStock, pImage } = this.data;
    if (!pName || !pPrice) {
      wx.showToast({ title: '请填写完整', icon: 'none' });
      return;
    }
    const imgPath = pImage ? pImage.replace(api.SERVER_URL, '') : '';
    api.createProduct({
      name: pName,
      price: parseFloat(pPrice),
      stock: parseInt(pStock) || 0,
      description: '',
      image: imgPath
    }).then(res => {
      wx.showToast({ title: res.msg || (res.ok ? '添加成功' : '失败'), icon: res.ok ? 'success' : 'none' });
      if (res.ok) {
        this.setData({ pName: '', pPrice: '', pStock: '', pImage: '' });
        this.loadProducts();
      }
    });
  },

  deleteProduct(e) {
    const id = e.currentTarget.dataset.id;
    wx.showModal({
      title: '确认删除',
      content: '确定要删除该商品吗？',
      success: (res) => {
        if (res.confirm) {
          api.deleteProduct(id).then(r => {
            wx.showToast({ title: r.msg || (r.ok ? '已删除' : '失败'), icon: r.ok ? 'success' : 'none' });
            if (r.ok) this.loadProducts();
          });
        }
      }
    });
  }
});
