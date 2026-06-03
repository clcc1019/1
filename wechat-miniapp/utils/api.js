var SERVER_URL = "http://101.201.171.255:5000";

function getApiBase() {
  try {
    return getApp().globalData.apiBase;
  } catch (e) {
    return SERVER_URL + "/api";
  }
}

function getToken() {
  try {
    return getApp().globalData.token;
  } catch (e) {
    return null;
  }
}

// Convert image path to full URL
function imgUrl(path) {
  if (!path) return "/images/home.png";
  if (path.indexOf("://") > -1) return path;
  return SERVER_URL + path;
}

function request(url, method, data) {
  return new Promise(function(resolve, reject) {
    var header = { "Content-Type": "application/json" };
    var token = getToken();
    if (token) header["Authorization"] = "Bearer " + token;

    wx.request({
      url: getApiBase() + url,
      method: method || "GET",
      header: header,
      data: data || null,
      success: function(res) {
        if (res.statusCode === 401) {
          wx.showToast({ title: "璇烽噸鏂扮櫥褰?, icon: "none" });
          setTimeout(function() {
            wx.switchTab({ url: "/pages/home/home" });
          }, 1000);
          reject(res.data);
          return;
        }
        resolve(res.data);
      },
      fail: function(err) {
        wx.showToast({ title: "缃戠粶閿欒", icon: "none" });
        reject(err);
      }
    });
  });
}

module.exports = {
  SERVER_URL: SERVER_URL,
  imgUrl: imgUrl,
  wxLogin: function(code, nickname) { return request("/wx-login", "POST", { code: code, nickname: nickname }); },
  login: function(phone, password) { return request("/login", "POST", { phone: phone, password: password }); },
  register: function(phone, password, invite_code) { return request("/register", "POST", { phone: phone, password: password, invitation_code: invite_code }); },
  getProducts: function() { return request("/products"); },
  createProduct: function(data) { return request("/admin/products", "POST", data); },
  deleteProduct: function(id) { return request("/admin/products/" + id, "DELETE"); },
  createOrder: function(data) { return request("/orders", "POST", data); },
  getOrders: function() { return request("/orders"); },
  getMe: function() { return request("/me"); },
  getMyStats: function() { return request("/my-stats"); },
  getRebates: function() { return request("/rebates"); },
  getChainInfo: function() { return request("/chain-info"); },
  getInvitees: function() { return request("/invitees"); },
  getBalanceLogs: function() { return request("/admin/balance-logs"); },
  getAvailableCoupons: function() { return request("/coupons/available"); },
  getMyCoupons: function() { return request("/my-coupons"); },
  claimCoupon: function(code) { return request("/coupons/claim", "POST", { coupon_code: code }); },
  getAdminUsers: function() { return request("/admin/users"); },
  getAdminOrders: function() { return request("/admin/orders"); },
  getAdminRebates: function() { return request("/admin/rebates"); },
  getAdminProducts: function() { return request("/admin/products"); },
  createAdminUser: function(data) { return request("/admin/users", "POST", data); },
  updateUserBalance: function(id, amount) { return request("/admin/users/" + id + "/balance", "PUT", { amount: amount }); },
  updateUserPassword: function(id, pw) { return request("/admin/users/" + id + "/password", "PUT", { password: pw }); },
  deleteUser: function(id) { return request("/admin/users/" + id, "DELETE"); },
  getAdminSettings: function() { return request("/admin/settings"); },
  updateAdminSettings: function(data) { return request("/admin/settings", "PUT", data); },
  createCoupon: function(data) { return request("/admin/coupons", "POST", data); },
  getRebateTiers: function() { return request("/admin/rebate-tiers"); },
  createRebateTier: function(data) { return request("/admin/rebate-tiers", "POST", data); }
};

