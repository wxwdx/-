const util = require('../../utils/util.js');
const api = require('../../config/api.js');

Page({
  data: {
    recognizing: false,
    src: '',
    resultMsg: '',
    loopRunning: false,
    loopTimer: null
  },

  recognizeOnce(callback) {
    if (this.data.recognizing) return;

    const ctx = wx.createCameraContext();
    const fs = wx.getFileSystemManager();
    const that = this;

    this.setData({
      recognizing: true,
      resultMsg: ''
    });

    ctx.takePhoto({
      quality: 'high',
      success(res) {
        const imgPath = res.tempImagePath;
        fs.readFile({
          filePath: imgPath,
          encoding: 'base64',
          success(readRes) {
            const baseImg = readRes.data;
            that.setData({
              src: imgPath
            });

            // 调用后端人脸搜索接口，后端判断是否在库中
            util.request(api.UserFaceSearch, { img: baseImg }, 'POST')
              .then(resp => {
                // util.request 已经返回的是后端的 res.data，这里直接取 resp.data
                const data = resp.data || resp;
                if (data && data.match === true && data.name) {
                  that.setData({
                    resultMsg: `识别成功：${data.name}`
                  });
                } else {
                  that.setData({
                    resultMsg: '识别失败：未在库中找到该人脸'
                  });
                }
              })
              .catch(() => {
                wx.showToast({
                  title: '识别失败，请稍后重试',
                  icon: 'none'
                });
              })
              .finally(() => {
                that.setData({ recognizing: false });
                if (typeof callback === 'function') callback();
              });
          },
          fail() {
            wx.showToast({
              title: '读取照片失败',
              icon: 'none'
            });
            that.setData({ recognizing: false });
            if (typeof callback === 'function') callback();
          }
        });
      },
      fail() {
        wx.showToast({
          title: '拍照失败，请重试',
          icon: 'none'
        });
        that.setData({ recognizing: false });
        if (typeof callback === 'function') callback();
      }
    });
  },

  // 单次识别按钮
  onRecognizeOnce() {
    this.recognizeOnce();
  },

  // 连续识别开关
  onToggleLoop() {
    const running = this.data.loopRunning;
    if (running) {
      // 停止循环
      if (this.data.loopTimer) {
        clearTimeout(this.data.loopTimer);
      }
      this.setData({
        loopRunning: false,
        loopTimer: null
      });
    } else {
      // 启动循环
      this.setData(
        {
          loopRunning: true
        },
        () => {
          this.startLoop();
        }
      );
    }
  },

  startLoop() {
    if (!this.data.loopRunning) return;

    // 如果当前还在识别中，稍后再尝试
    if (this.data.recognizing) {
      const timer = setTimeout(() => this.startLoop(), 800);
      this.setData({ loopTimer: timer });
      return;
    }

    // 进行一次识别，结束后再下一次
    this.recognizeOnce(() => {
      if (!this.data.loopRunning) return;
      const timer = setTimeout(() => this.startLoop(), 1200); // 每约 1.2s 识别一次
      this.setData({ loopTimer: timer });
    });
  },

  error(e) {
    console.log(e.detail);
  }
});
