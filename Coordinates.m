% FJ=25;
% x=zeros(FJ+1);
% y=zeros(FJ+1);
% x(2:FJ+1)=xlsread("桂山数据.xlsx",'I2:I26');
% y(2:FJ+1)=xlsread("桂山数据.xlsx",'J2:J26');
% scatter(x(2:FJ+1),y(2:FJ+1),'filled');
% hold on;
% for  j=1:length(x)
%    text(x(j),y(j),num2str(j));
% end
% xlabel('x(m)')
% ylabel('y(m)')


modal1= xlsread("Regular Costs.xlsx",'A2:A2001');
modal2= xlsread("Regular Costs.xlsx",'E2:E2001');
modal3= xlsread("Regular Costs.xlsx",'I2:I2001');
iteration =2000;
for i=1:iteration
    xx(i) = modal1(i,1);
    yy(i)= modal2(i,1);
    zz(i)= modal3(i,1);
end
figure
plot(xx)
hold on
plot(yy)
plot (zz)
xlabel("No of iterations")
ylabel("Cost/Yuan")