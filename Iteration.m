modal1= xlsread("Whisker data",'G2:G2001');
modal2= xlsread("Whisker data",'H2:H2001');
modal3= xlsread("Whisker data",'I2:I2001');
niche_pso = xlsread("Whisker data", 'L2:L2001');
iteration =2000;
for i=1:iteration
    xx(i) = modal1(i,1);
    yy(i)= modal2(i,1);
    zz(i)= modal3(i,1);
    ww(i) = niche_pso(i,1);
end
figure
plot(xx)
hold on
plot(yy)
plot (zz)
plot(ww)
xlabel("No of iterations")
ylabel("Cost/Yuan")

% FJ=27;
% x(2:FJ+1) = xlsread('桂山数据.xlsx','A2:A28');
% y(2:FJ+1) = xlsread('桂山数据.xlsx','B2:B28');
% figure
% scatter(x(2:FJ+1),y(2:FJ+1),18,'k');
% hold on;
% xlabel ('x(m)')
% ylabel ('y(m)')
