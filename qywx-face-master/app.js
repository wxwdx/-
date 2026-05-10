//app.js
App({
  onLaunch: function () {
    // 本地存储登录信息
    try {
      const userInfoStr = wx.getStorageSync('userInfo');
      if (userInfoStr) {
        this.globalData.userInfo = JSON.parse(userInfoStr);
      }
      const token = wx.getStorageSync('token');
      if (token) {
        this.globalData.token = token;
      }
    } catch (e) {
      console.log(e);
    }
  },
  
  globalData: {
    userInfo: {
      nickname: '点击登录',
      avatar: 'http://yanxuan.nosdn.127.net/8945ae63d940cc42406c3f67019c5cb6.png'
    },
    token: '',
  }
})