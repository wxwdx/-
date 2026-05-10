const util = require('../../../utils/util.js');
const api = require('../../../config/api.js');

Page({
  data: {
    users: [],
    uploading: false
  },

  onAddUser() {
    const users = this.data.users.concat({
      name: '',
      imagePath: '',
      imageBase64: ''
    });
    this.setData({ users });
  },

  onRemoveUser(e) {
    const index = e.currentTarget.dataset.index;
    const users = this.data.users.slice();
    users.splice(index, 1);
    this.setData({ users });
  },

  onNameInput(e) {
    const index = e.currentTarget.dataset.index;
    const value = e.detail.value;
    const key = `users[${index}].name`;
    this.setData({ [key]: value });
  },

  onChooseImage(e) {
    const index = e.currentTarget.dataset.index;
    const fs = wx.getFileSystemManager();
    const that = this;

    wx.chooseImage({
      count: 3, // 最多可以选择3张图片（进一步限制）
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success(res) {
        const tempFilePaths = res.tempFilePaths;
        console.log('选择了', tempFilePaths.length, '张图片');
        
        // 处理多张图片
        const processImages = tempFilePaths.map((tempFilePath, imgIndex) => {
          return new Promise((resolve, reject) => {
            // 读取原始图片大小
            fs.getFileInfo({
              filePath: tempFilePath,
              success: function(info) {
                console.log(`原始图片 ${imgIndex+1} 大小: ${(info.size / 1024).toFixed(2)} KB`);
                
                // 压缩图片（更强的压缩）
                wx.compressImage({
                  src: tempFilePath,
                  quality: 30, // 压缩质量，30%（更强的压缩）
                  success: function(compressRes) {
                    // 读取压缩后的图片大小
                    fs.getFileInfo({
                      filePath: compressRes.tempFilePath,
                      success: function(compressInfo) {
                        console.log(`压缩后图片 ${imgIndex+1} 大小: ${(compressInfo.size / 1024).toFixed(2)} KB`);
                        
                        // 读取压缩后的图片
                        fs.readFile({
                          filePath: compressRes.tempFilePath,
                          encoding: 'base64',
                          success(readRes) {
                            console.log(`Base64数据大小 ${imgIndex+1}: ${(readRes.data.length / 1024).toFixed(2)} KB`);
                            resolve({
                              path: compressRes.tempFilePath,
                              base64: readRes.data
                            });
                          },
                          fail() {
                            reject();
                          }
                        });
                      },
                      fail() {
                        reject();
                      }
                    });
                  },
                  fail() {
                    reject();
                  }
                });
              },
              fail() {
                reject();
              }
            });
          });
        });

        Promise.all(processImages)
          .then(results => {
            console.log('处理完成', results.length, '张图片');
            const currentUsers = that.data.users;
            const currentName = currentUsers[index]?.name || '';
            
            // 如果当前行已有数据，保留第一张，其余创建新行
            const newUsers = [...currentUsers];
            
            // 更新当前行的第一张图片
            newUsers[index] = {
              name: currentName,
              imagePath: results[0].path,
              imageBase64: results[0].base64
            };
            
            // 为其余图片创建新行
            for (let i = 1; i < results.length; i++) {
              newUsers.push({
                name: currentName, // 使用相同的姓名
                imagePath: results[i].path,
                imageBase64: results[i].base64
              });
            }
            
            console.log('更新后用户数据:', newUsers.length, '条');
            that.setData({ users: newUsers });
          })
          .catch(() => {
            wx.showToast({
              title: '读取图片失败',
              icon: 'none'
            });
          });
      }
    });
  },

  onSubmitBatch() {
    if (this.data.uploading) return;

    const payload = this.data.users
      .map(item => ({
        name: (item.name || '').trim(),
        img: item.imageBase64
      }))
      .filter(item => item.name && item.img);

    if (!payload.length) {
      wx.showToast({
        title: '请至少完善一条姓名和照片',
        icon: 'none'
      });
      return;
    }

    this.setData({ uploading: true });

    util.request(api.UserBatchRegister, { users: payload }, 'POST')
      .then(res => {
        wx.showToast({
          title: '上传成功',
          icon: 'success'
        });
        this.setData({
          users: []
        });
      })
      .catch(() => {
        wx.showToast({
          title: '上传失败，请稍后重试',
          icon: 'none'
        });
      })
      .finally(() => {
        this.setData({ uploading: false });
      });
  }
});
