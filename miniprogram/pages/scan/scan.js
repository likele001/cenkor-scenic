const app = getApp()

Page({
  data: {
    token: '',
    pointId: null,
    pointName: '',
    scanning: false,
  },

  onLoad(options) {
    const token = wx.getStorageSync('token')
    if (!token) {
      wx.showToast({ title: '请先登录', icon: 'none' })
      return
    }
    this.setData({ token })

    if (options.pointId) {
      this.setData({ pointId: parseInt(options.pointId) })
      this.loadPointInfo()
    }
  },

  loadPointInfo() {
    wx.request({
      url: app.globalData.apiBase + '/points/' + this.data.pointId,
      header: { Authorization: 'Bearer ' + this.data.token },
      success: (res) => {
        if (res.data.code === 0) {
          this.setData({ pointName: res.data.data.name })
        }
      },
    })
  },

  scanQR() {
    this.setData({ scanning: true })
    wx.scanCode({
      onlyFromCamera: false,
      success: (res) => {
        const qr = res.result
        wx.showLoading({ title: '解析中...' })
        wx.request({
          url: app.globalData.apiBase + '/points/resolve-qr?token=' + qr,
          header: { Authorization: 'Bearer ' + this.data.token },
          success: (r) => {
            wx.hideLoading()
            if (r.data.code === 0 && r.data.data) {
              this.setData({ pointId: r.data.data.id, pointName: r.data.data.name })
              wx.navigateTo({ url: '/pages/inspection/inspection?pointId=' + r.data.data.id })
            } else {
              wx.showToast({ title: '无效二维码', icon: 'none' })
            }
          },
          fail: () => {
            wx.hideLoading()
            wx.showToast({ title: '解析失败', icon: 'none' })
          },
        })
      },
      fail: () => {
        this.setData({ scanning: false })
      },
    })
  },
})
