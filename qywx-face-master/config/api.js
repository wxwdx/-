const ApiRootUrl = 'http://192.168.43.205:8360/';

module.exports = {
  UserLoginByWechat: ApiRootUrl + 'user/login/loginByWechat', //微信登录
  UserFaceRegister: ApiRootUrl + 'aip/faceClient/face', // 获取用户(人脸储存)数据
  UserSetFace: ApiRootUrl + 'aip/faceClient/faceAdd', // 注册用户
  UserFaceSearch: ApiRootUrl + 'aip/faceClient/faceSearch', // 人脸搜索
  UserFaceDetect: ApiRootUrl + 'aip/faceClient/faceDetect',
  UserBatchRegister: ApiRootUrl + 'aip/faceClient/faceBatchAdd' // 批量注册用户人脸（后端自行实现）
}