App({
  globalData: {
    baseUrl: "http://localhost:8900/api/v1",
    token: "",
  },
  onLaunch() {
    const token = wx.getStorageSync("token");
    if (token) {
      this.globalData.token = token;
    }
  },
});
