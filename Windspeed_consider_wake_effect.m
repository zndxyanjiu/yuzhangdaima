% Sample wind speed data (considering wake effect)
wind_speed_data = [8.2, 7.5, 6.8, 8.0, 7.0, 5.5, 6.2, 7.8, 6.5, 7.0, 8.5];

% Plot histogram
figure;
histogram(wind_speed_data, 'BinWidth', 1, 'Normalization', 'probability');
xlabel('Wind Speed (m/s)');
ylabel('Probability');
title('Wind Speed Distribution Considering Wake Effect');

% Add mean and median lines
hold on;
mean_speed = mean(wind_speed_data);
median_speed = median(wind_speed_data);
line([mean_speed, mean_speed], ylim, 'Color', 'r', 'LineWidth', 1, 'LineStyle', '--');
line([median_speed, median_speed], ylim, 'Color', 'b', 'LineWidth', 1, 'LineStyle', '--');
legend('Wind Speed Distribution', 'Mean', 'Median', 'Location', 'best');
hold off;
Sample wind speed data for different wind directions
