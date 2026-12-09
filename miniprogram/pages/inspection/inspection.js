const app = getApp()

Page({
  data: {
    token: '',
    pointId: null,
    pointName: '',
    result: 'normal',
    remark: '',
    photos: [],
    lng: null,
    lat: null,
    gpsValid: true,
    submitting: false,
  },

  onLoad(options) {
    const token = wx.getStorageSync('token')
    if (!token) {
      wx.showToast({ title: '请先登录', icon: 'none' })
      return
    }
    this.setData({ token, pointId: parseInt(options.pointId) })
    this.loadPointInfo()
    this.getLocation()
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

  getLocation() {
    wx.getLocation({
      type: 'gcj02',
      success: (res) => {
        this.setData({ lng: res.longitude, lat: res.latitude })
      },
      fail: () => {
        wx.showToast({ title: '无法获取定位', icon: 'none' })
      },
    })
  },

  selectResult(e) {
    this.setData({ result: e.currentTarget.dataset.result })
  },

  onRemarkInput(e) {
    this.setData({ remark: e.detail.value })
  },

  choosePhoto() {
    const remaining = 3 - this.data.photos.length
    if (remaining <= 0) {
      wx.showToast({ title: '最多3张照片', icon: 'none' })
      return
    }
    wx.chooseMedia({
      count: remaining,
      mediaType: ['image'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const newPhotos = res.tempFiles.map(f => f.tempFilePath)
        this.setData({ photos: [...this.data.photos, ...newPhotos] })
      },
    })
  },

  removePhoto(e) {
    const idx = e.currentTarget.dataset.idx
    const photos = [...this.data.photos]
    photos.splice(idx, 1)
    this.setData({ photos })
  },

  previewPhoto(e) {
    const idx = e.currentTarget.dataset.idx
    wx.previewImage({ current: this.data.photos[idx], urls: this.data.photos })
  },

  async submit() {
    if (this.data.submitting) return
    this.setData({ submitting: true })

    try {
      // 上传照片
      const fileIds = []
      for (const fp of this.data.photos) {
        const uploadRes = await new Promise((resolve, reject) => {
          wx.uploadFile({
            url: app.globalData.apiBase + '/files/upload',
            filePath: fp,
            name: 'file',
            header: { Authorization: 'Bearer ' + this.data.token },
            success: resolve,
            fail: reject,
          })
        })
        const uploadData = JSON.parse(uploadRes.data)
        if (uploadData.code === 0) {
          fileIds.push(uploadData.data.file_id)
        }
      }

      // 提交巡检
      const res = await new Promise((resolve, reject) => {
        wx.request({
          url: app.globalData.apiBase + '/inspections',
          method: 'POST',
          data: {
            point_id: this.data.pointId,
            result: this.data.result,
            remark: this.data.remark || null,
            lng: this.data.lng,
            lat: this.data.lat,
            gps_valid: this.data.gpsValid,
            file_ids: fileIds,
          },
          header: { Authorization: 'Bearer ' + this.data.token },
          success: resolve,
          fail: reject,
        })
      })

      if (res.data.code === 0) {
        wx.showToast({ title: '提交成功', icon: 'success' })
        setTimeout(() => wx.navigateBack(), 1500)
      } else {
        wx.showToast({ title: res.data.msg || '提交失败', icon: 'none' })
      }
    } catch (e) {
      wx.showToast({ title: '网络错误', icon: 'none' })
    } finally {
      this.setData({ submitting: false })
    }
  },
})
