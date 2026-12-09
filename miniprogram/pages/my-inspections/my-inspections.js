const app = getApp()

Page({
  data: {
    token: '',
    list: [],
    total: 0,
    page: 1,
    loading: false,
  },

  onShow() {
    const token = wx.getStorageSync('token')
    if (!token) return
    this.setData({ token })
    this.loadList()
  },

  loadList() {
    if (this.data.loading) return
    this.setData({ loading: true })
    wx.request({
      url: app.globalData.apiBase + '/inspections/my?page=' + this.data.page + '&size=20',
      header: { Authorization: 'Bearer ' + this.data.token },
      success: (res) => {
        if (res.data.code === 0) {
          this.setData({
            list: res.data.data.list,
            total: res.data.data.total,
          })
        }
      },
      complete: () => this.setData({ loading: false }),
    })
  },

  onReachBottom() {
    if (this.data.list.length < this.data.total) {
      this.setData({ page: this.data.page + 1 })
      this.loadList()
    }
  },
})
