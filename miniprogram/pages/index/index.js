const app = getApp()

Page({
  data: {
    token: '',
    pending: [],
    todayCount: 0,
    doneCount: 0,
  },

  onShow() {
    const token = wx.getStorageSync('token')
    if (!token) {
      wx.redirectTo({ url: '/pages/scan/scan' })
      return
    }
    this.setData({ token })
    this.loadPending()
  },

  loadPending() {
    wx.request({
      url: app.globalData.apiBase + '/inspections/today-pending',
      header: { Authorization: 'Bearer ' + this.data.token },
      success: (res) => {
        if (res.data.code === 0) {
          const pending = res.data.data || []
          this.setData({
            pending,
            todayCount: pending.length,
          })
        }
      },
    })
  },

  goScan() {
    wx.navigateTo({ url: '/pages/scan/scan' })
  },

  goInspection(e) {
    const pointId = e.currentTarget.dataset.id
    wx.navigateTo({ url: '/pages/inspection/inspection?pointId=' + pointId })
  },
})
