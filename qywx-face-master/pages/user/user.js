const util = require('../../utils/util.js');
const api = require('../../config/api.js');

Page({
  data: {
    // 单个注册
    singleName: '',
    singleRegistering: false,
    singleResult: '',

    // 批量导入
    users: [
      {
        name: '',
        imagePath: '',
        imageBase64: ''
      }
    ],
    uploading: false
  },

  // 跳转到人脸识别（门禁）界面
  goToFace() {
    wx.navigateTo({
      url: '/pages/face/face'
    });
  },

  // 单个用户注册相关
  onSingleNameInput(e) {
    this.setData({
      singleName: e.detail.value
    });
  },

  onSingleRegister() {
    const name = (this.data.singleName || '').trim();
    if (!name) {
      wx.showToast({
        title: '请先输入姓名',
        icon: 'none'
      });
      return;
    }

    if (this.data.singleRegistering) return;

    this.setData({
      singleRegistering: true,
      singleResult: ''
    });

    const ctx = wx.createCameraContext();
    const fs = wx.getFileSystemManager();
    const that = this;

    ctx.takePhoto({
      quality: 'high',
      success(res) {
        const imgPath = res.tempImagePath;
        fs.readFile({
          filePath: imgPath,
          encoding: 'base64',
          success(readRes) {
            const baseImg = readRes.data;
            // 先做人脸检测，确保至少检测到一张人脸
            util.request(api.UserFaceDetect, { img: baseImg }, 'POST')
              .then(detectRes => {
                // 我们自己的后端返回的是 { errno:0, data:{ face_num: N } }
                const info = detectRes.data; // 这里直接取 data
                const faceNum = info && info.face_num;
                // 只要检测到 >=1 张人脸就允许注册
                if (!faceNum || faceNum < 1) {
                  wx.showToast({
                    title: '未检测到人脸，请靠近一些重试',
                    icon: 'none'
                  });
                  that.setData({ singleRegistering: false });
                  return;
                }
                // 通过检测后，走注册接口
                return util.request(api.UserSetFace, {
                  img: baseImg,
                  username: name
                }, 'POST');
              })
              .then(registerRes => {
                if (!registerRes) return;
                wx.showToast({
                  title: '注册成功',
                  icon: 'success'
                });
                that.setData({
                  singleRegistering: false,
                  singleResult: `注册成功：${name}`
                });
              })
              .catch(() => {
                wx.showToast({
                  title: '注册失败，请稍后重试',
                  icon: 'none'
                });
                that.setData({ singleRegistering: false });
              });
          },
          fail() {
            wx.showToast({
              title: '读取照片失败',
              icon: 'none'
            });
            that.setData({ singleRegistering: false });
          }
        });
      },
      fail() {
        wx.showToast({
          title: '拍照失败，请重试',
          icon: 'none'
        });
        that.setData({ singleRegistering: false });
      }
    });
  },

  onCameraError(e) {
    console.log('camera error', e);
  },

  // 批量导入相关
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

  onBatchNameInput(e) {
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

    // 分批上传，每次最多2张（进一步减少单次数据量）
    const batchSize = 2;
    const batches = [];
    for (let i = 0; i < payload.length; i += batchSize) {
      batches.push(payload.slice(i, i + batchSize));
    }

    let currentBatch = 0;
    const totalBatches = batches.length;

    const uploadBatch = () => {
      if (currentBatch >= totalBatches) {
        wx.showToast({
          title: '上传成功',
          icon: 'success'
        });
        this.setData({
          users: [
            {
              name: '',
              imagePath: '',
              imageBase64: ''
            }
          ]
        });
        this.setData({ uploading: false });
        return;
      }

      const currentPayload = batches[currentBatch];
      currentBatch++;

      console.log(`上传批次 ${currentBatch}/${totalBatches}，数量：${currentPayload.length}`);

      util.request(api.UserBatchRegister, { users: currentPayload }, 'POST')
        .then((res) => {
          console.log('批次上传成功', res);
          // 继续上传下一批
          uploadBatch();
        })
        .catch((err) => {
          console.log('批次上传失败', err);
          wx.showToast({
            title: `上传失败，请稍后重试 (批次 ${currentBatch}/${totalBatches})`,
            icon: 'none'
          });
          this.setData({ uploading: false });
        });
    };

    // 开始上传
    console.log(`共 ${totalBatches} 批次，开始上传`);
    uploadBatch();
  }
});
