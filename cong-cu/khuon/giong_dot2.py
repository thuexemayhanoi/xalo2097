"""Năm bộ mẫu giọng tham chiếu V1. Chỉ dùng preset nội bộ VieNeu-TTS, không dùng mẫu người thật."""
from pathlib import Path
import json,sys,subprocess,tempfile,os,math
import numpy as np
SETS={
9:('Kỹ sư ngủ đông','Mai Anh',.90,-.14,[
'Tôi đã tỉnh rồi.', 'Cho tôi xem ánh đèn.', 'Căn phòng lạnh quá.', 'Để tôi thở một lúc.',
'Tôi tìm cái hộp màu xanh.', 'Hình như tôi đã nhớ ra.', 'Tôi cần xem lại trang cuối.',
'Ta cứ đi theo đường sáng.', 'Tôi sẽ đi cùng mọi người.', 'Bây giờ thì phải bắt đầu.']),
10:('Cha của Khải','Minh Đức',.95,-.16,[
'Tôi biết anh đang nghe.', 'Cái máy vẫn còn chạy.', 'Đừng bỏ tờ giấy ở lại.',
'Tôi đã nhìn thấy ánh đèn.', 'Cứ đứng yên ở đó.', 'Anh mở cửa khi cần.',
'Tôi nhớ cái xe cũ.', 'Ta gặp nhau ở cuối đường.', 'Để tôi nói thêm một câu.', 'Tôi sẽ chờ anh ở đây.']),

12:('Trưởng trạm thu phí','Hải Đăng',.97,-.29,[
'Đến lượt tôi nói rồi.', 'Chẳng ai bảo phải vội.', 'Anh nhìn kỹ thêm đi.', 'Cái biển này nói rõ rồi.',
'Tôi vẫn đang đợi đấy.', 'Cửa bên này đã đóng.', 'Tôi tưởng anh đã biết.', 'Chưa đến giờ đâu nhé.',
'Cứ nói tiếp đi nào.', 'Đúng là một ngày dài.']),
13:('Trưởng làng','Mai Anh',.90,-.45,[
'Tôi sẽ đi cùng mọi người.', 'Ánh đèn vẫn còn sáng.', 'Hãy giữ tờ giấy này.', 'Chúng ta cần thêm nước.',
'Anh nhớ đi theo đường cũ.', 'Nếu trời mưa, hãy quay về.', 'Cửa nhà kho chưa mở.', 'Tôi biết chuyện đó rồi.',
'Không ai ở lại một mình.', 'Chúng ta cùng đi thôi.']),
17:('Con gái của Robot Số 0','Ngọc Huyền',.95,.06,[
'Em để tấm ảnh ở đây.', 'Chỗ này yên tĩnh quá.', 'Em vẫn nhớ lời anh.', 'Hôm nay mình đi cùng nhau.',
'Cho em đứng thêm một lát.', 'Chị có thấy con đường không?', 'Đừng quên cái túi nhỏ.', 'Tôi đang ở phía này.',
'Em sẽ chờ dưới ánh đèn.', 'Ta sẽ gặp lại nhau.']),
19:('Robot Số 0','Minh Đức',.94,-.52,[
'Tôi nhớ ánh đèn đó.', 'Anh đừng lo cho tôi.', 'Cái này vẫn dùng được.', 'Tôi sẽ đứng lại đây.',
'Để tôi giữ cánh cửa.', 'Chúng ta đi cùng nhau.', 'Tờ giấy vẫn còn nguyên.', 'Tôi đang đợi câu trả lời.',
'Tôi hiểu điều cô nói.', 'Bây giờ hãy về nhà.']),

7:('Thầy Lâm','Thiền Tâm Đức',.86,-.64,[
'Tôi vẫn nhớ chiếc xe cũ.', 'Lấy giúp tôi cái hộp nhỏ.', 'Chậm một chút thôi.', 'Hôm nay trời trở lạnh.',
'Cho tôi xem tấm ảnh.', 'Tôi để kính trên bàn.', 'Đừng để trà nguội.', 'Đây là cái máy cũ.',
'Bây giờ thì rõ rồi.', 'Tôi sẽ chờ ở trong nhà.']),
8:('Người gác đèo','Minh Đức',.94,-.78,[
'Gió thổi cả buổi rồi.', 'Anh đứng gần đèn nhé.', 'Tôi sẽ mở cửa bên này.', 'Đêm nay trời lạnh.',
'Ở đây không có ai khác.', 'Nhìn cái biển trước mặt.', 'Cửa kia chưa mở đâu.', 'Xin đứng sát mái hiên.',
'Đợi gió nhẹ rồi đi.', 'Tôi nhìn thấy ánh đèn.']),
18:('Thị trưởng thị trấn','Minh Đức',.92,-.38,[
'Mọi người chờ ở đây.', 'Căn nhà còn sáng đèn.', 'Hôm nay đường dài quá.', 'Ta nghỉ ở đây nhé.',
'Tôi sẽ mở cửa.', 'Đừng quên chùm chìa khóa.', 'Tôi nhận ra con đường này.', 'Chúng ta vẫn còn thời gian.',
'Anh cứ đi trước.', 'Tôi sẽ nghe thêm một lần.']),
20:('Drovik hư cấu','Hải Đăng',.94,-.85,[
'Tôi hiểu rồi.', 'Để cửa mở thêm một lúc.', 'Nói nhỏ thôi.', 'Nói cho tôi biết.',
'Tôi sẽ đợi ở đây.', 'Những câu đó chưa đủ.', 'Ta còn một lựa chọn.', 'Không phải lúc quay về.',
'Giữ nguyên ánh sáng.', 'Giờ thì hãy im lặng.']),

14:('Bác sĩ đoàn','Mai Anh',.94,.02,[
'Chậm thôi. Anh cứ ngồi xuống.', 'Để tôi đo lại một lần.', 'Túi nhỏ nằm ngay cạnh ghế.', 'Mời chị nghỉ một lát.',
'Bình tĩnh, tôi đang ở đây.', 'Anh có nghe rõ không?', 'Xin giữ yên tay một chút.', 'Tôi sẽ kiểm lại ngay.',
'Giờ thì mọi người yên tâm.', 'Anh nhớ giữ ấm nhé.']),
15:('Nữ tài xế 07','Đoan Trang',1.08,.09,[
'Tôi nghe rõ. Đến lượt anh.', 'Đường trước mặt đang trống.', 'Giữ khoảng cách với xe sau.',
'Tôi sẽ dừng ở mái hiên.', 'Đừng quên chiếc radio.', 'Xin nhắc lại con số cuối.',
'Ta đến đúng giờ rồi.', 'Vặn đèn thấp xuống một chút.', 'Đã rõ. Tôi tiếp tục đi.', 'Tôi chờ ở đầu dãy nhà.']),
16:('Tài xế 09','Hải Đăng',1.06,.20,[
'Anh ơi, tôi đến hơi sớm.', 'Cho tôi đôi găng tay.', 'Chờ tôi một chút.',
'Tôi có nhìn nhầm đèn không?', 'Tôi cất giấy vào túi.', 'Tôi đang nghe đây.',
'Mọi người đến đủ chưa?', 'Vậy là mình đi đúng lối.', 'Tôi ổn rồi.', 'Anh đi trước, tôi theo sau.']),
22:('Robot trẻ em Bạch Giáp','Quỳnh Anh',.98,.18,[
'Ôi, đèn màu xanh.', 'Cái gì ở đó?', 'Cho em nhìn với.', 'Em nghe tiếng gió.',
'Cái mũ này nhẹ quá.', 'Mình đi đâu nhỉ?', 'Em muốn hỏi nữa.', 'Cái hộp này sáng kìa.',
'Em nhớ đường rồi.', 'Mai mình gặp lại nhé.']),

2:('An','Ngọc Huyền',1.04,.36,[
'Em đã đánh dấu đường về.', 'Tấm bản đồ này chưa khô mực.', 'Nhanh lên, cửa sắp khép rồi!',
'Đợi em một nhịp. Chưa đến lượt mình.', 'Để em tự đọc con số cuối.', 'Tôi nghe có tiếng gõ bên kia.',
'Đừng cất cuốn sổ ấy vội.', 'Chỉ cần thay viên pin nhỏ thôi.', 'Nghe rõ. Em sẽ quay lại ngay.', 'Mình đi cùng nhau nhé.']),
3:('Ông Bảy','Thiền Tâm Đức',.89,-.47,[
'Chậm thôi. Cái đồng hồ này già hơn tôi.', 'Phải lau cái bàn trước đã.', 'Tôi để kính ở trên đầu à?',
'Rót cho tôi nửa cốc thôi.', 'Tờ giấy cũ biết giữ lời hơn tôi.', 'Chờ gió lặng rồi ta tính tiếp.',
'Cái ghế đó hơi lỏng chân.', 'Tôi nhớ lối qua sân sau.', 'Trà còn nóng. Để tôi rót.', 'Cứ cười đi. Tôi cũng thấy buồn cười.']),
5:('Trâu Sắt','Xuân Vĩnh',.95,-2.1,[
'Tôi đã nghe thấy tiếng anh.', 'Hộp dụng cụ đang ở đây.', 'Tôi đứng yên ở trong gara.', 'Cánh cửa trước đã mở rồi.', 'Hai ngọn đèn vẫn còn sáng.',
'Tôi sẽ đợi anh ở đây.', 'Đoạn đường trước mặt rất hẹp.', 'Khải, anh hãy nhìn lại.', 'Tôi đã nhận được tín hiệu.', 'Động cơ vẫn chạy bình thường.']),
6:('Điều Phối','Minh Đức',1.01,-.24,[
'Xin chào. Đèn hành lang đã bật.', 'Xin chờ đúng thứ tự.', 'Mức sáng đã được điều chỉnh.',
'Thông báo này không cần hồi đáp.', 'Lối bên trái hiện đang trống.', 'Vui lòng đọc lại ký hiệu.',
'Xin giữ khoảng cách với cửa.', 'Yêu cầu đã được tiếp nhận.', 'Đồng hồ đang được đồng bộ.', 'Kết thúc thông báo. Xin cảm ơn.']),
11:('Vị khách bí ẩn','Thanh Bình',.94,.26,[
'Xin phép. Tôi đứng đây được chứ?', 'Cảm ơn anh đã giữ chỗ.', 'Tôi chỉ cần hỏi một câu.',
'Xin đừng mở phong bì lúc này.', 'Có lẽ chúng ta từng gặp nhau.', 'Tôi từng thấy đèn màu xanh.',
'Tôi không muốn làm phiền lâu.', 'Xin gửi lời chào của tôi.', 'Nếu tiện, anh để sách lại đây.', 'Hẹn gặp lại vào một ngày yên gió.']),
}
MOODS=['thuong','y_nhi','gap','giu_nhip','quyet','quan_sat','ha_giong','thuong','nhe_nhom','ket']
def ff(args,**kw):return subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],check=True,**kw)
def build(code,where,t=None):
 from vieneu import Vieneu
 r=Path(where);r.mkdir(parents=True,exist_ok=True)
 k=int(code[-3:]);name,voice,base,shift,lines=SETS[k]
 t=t or Vieneu(device='cpu',backend='onnx',precision=os.getenv('XALO_VIENEUPREC','int8'),threads=3)
 key=t.resolve_voice_name(voice)
 assert key and len(lines)==10,(voice,'preset not found')
 meta=[]
 with tempfile.TemporaryDirectory() as td:
  raw=Path(td)/'r.wav'
  for j,line in enumerate(lines,1):
   mood=MOODS[j-1]
   speed=base+((.10 if k==2 else .04) if mood=='gap' else -.025 if mood=='ha_giong' else 0)
   sem=shift+(.11 if mood=='gap' else -.12 if mood=='ha_giong' else 0)
   if k in (5,6):speed=base;sem=shift
   pitch=2**(sem/12)
   seed=2097+k*101+j
   np.random.seed(seed)
   arr=t.infer(line,voice=key)
   t.save(arr,str(raw))
   chain=f'aresample=48000,asetrate={round(48000*pitch)},aresample=48000,atempo={speed/pitch:.6f},highpass=f={56 if k==5 else 72}'
   if k==3:chain+=',equalizer=f=510:t=q:w=1:g=2,lowpass=f=7400'
   if k==5:chain+=',equalizer=f=115:t=q:w=1.2:g=2.5,lowpass=f=6800,tremolo=f=22:d=0.10,aecho=0.90:0.85:24:0.08'
   if k==6:chain+=',equalizer=f=1300:t=q:w=1.7:g=2,lowpass=f=6200'
   if k==11:chain+=',lowpass=f=6800'
   if k==7:chain+=',tremolo=f=4.2:d=0.065,lowpass=f=7100'
   if k==8:chain+=',equalizer=f=375:t=q:w=1.3:g=1.4,lowpass=f=6500'
   if k==18:chain+=',lowpass=f=6700'
   if k==20:chain+=',highpass=f=95,lowpass=f=6900,aecho=0.96:0.93:15:0.035'
   if k==12:chain+=',equalizer=f=1300:t=q:w=1:g=1.8'
   if k==13:chain+=',lowpass=f=6950'
   if k==17:chain+=',equalizer=f=3300:t=q:w=1.5:g=-1.1'
   if k==19:chain+=',equalizer=f=1240:t=q:w=1.4:g=2.2,aecho=0.95:0.92:16:0.068,lowpass=f=7240'
   if k==9 and j<5:chain+=',lowpass=f=6350'
   if k==10:chain+=',highpass=f=135,lowpass=f=5940,aecho=0.96:0.90:17:0.062'
   y=np.frombuffer(ff(['-i',raw,'-af',chain,'-ac',1,'-f','f32le','pipe:1'],stdout=subprocess.PIPE).stdout,'<f4').copy()
   z=np.flatnonzero(abs(y)>max(.003,.032*np.max(abs(y))));assert len(z)>900,(code,j)
   y=y[max(0,z[0]-3600):min(len(y),z[-1]+6600)]
   if len(y)/48000>6.25: raise ValueError(f'{code}: câu {j} dài hơn 6,25 s')
   y=np.pad(y,(3000,4100))
   v=min(10**((-24 if k==11 else -21)/20)/max(float(np.sqrt(np.mean(y*y))),1e-8),.640/max(1e-8,float(max(abs(y)))))
   y*=v;f=r/f'{code}-{j:02d}.wav'
   ff(['-f','f32le','-ar',48000,'-ac',1,'-i','pipe:0','-c:a','pcm_s24le',f],input=y.astype('<f4').tobytes())
   meta.append(dict(tep=f.name,cau=line,cam_xuc=mood,tempo=speed,pitch_semitone=sem,seed=seed,giay=round(len(y)/48000,5)))
   print('sample',code,j,meta[-1]['giay'],flush=True)
  clips=''.join(f"file '{r.resolve()}/{a['tep']}'\n" for a in meta)
  lst=Path(td)/'concat.txt';lst.write_text(clips)
  ff(['-f','concat','-safe','0','-i',lst,'-lavfi','showspectrumpic=s=640x360:legend=disabled:fscale=log',r/'preview.png'])
 (r/'voice.json').write_text(json.dumps(dict(ma=code,nhan_vat=name,engine='VieNeu-TTS 3.8.7 v3 Turbo ONNX CPU',precision=os.getenv('XALO_VIENEUPREC','int8'),preset=key,samples=meta),ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
 from vieneu import Vieneu
 t=Vieneu(device='cpu',backend='onnx',precision=os.getenv('XALO_VIENEUPREC','int8'),threads=3)
 for c,w in zip(sys.argv[1::2],sys.argv[2::2]):build(c,w,t)
